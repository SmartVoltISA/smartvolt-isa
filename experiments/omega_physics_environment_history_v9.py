#!/usr/bin/env python3
"""Ω-PHYSICS v9: environment history, scrambling, and partial recovery.

Three qubits: system S and environment qubits E1,E2.
S starts in |+>; each environment qubit starts in |0>.
Controlled-Ry(pi/2) records the S branch in each environment qubit.
A deterministic generic two-qubit unitary then evolves the environment.
Only E1 is accessible for partial uncomputation.

Compare:
1) no environment evolution (U_E = identity);
2) unknown U_E, not reversed;
3) known U_E, exactly reversed before partial uncomputation.

The global environment unitary preserves the overlap of the full conditional
environment states. It can nevertheless redistribute branch information
between E1 and E2, changing what can be recovered from E1 alone.
"""
from __future__ import annotations
import numpy as np

I2 = np.eye(2, dtype=complex)


def ry(theta: float) -> np.ndarray:
    return np.array([[np.cos(theta / 2), -np.sin(theta / 2)],
                     [np.sin(theta / 2), np.cos(theta / 2)]], dtype=complex)


def kron_all(matrices: list[np.ndarray]) -> np.ndarray:
    out = np.array([[1.0]], dtype=complex)
    for matrix in matrices:
        out = np.kron(out, matrix)
    return out


def controlled_ry_full(theta: float, env_qubit: int) -> np.ndarray:
    # Qubit order: S=0, E1=1, E2=2.
    out = np.zeros((8, 8), dtype=complex)
    rotation = ry(theta)
    for column in range(8):
        bits = [(column >> 2) & 1, (column >> 1) & 1, column & 1]
        if bits[0] == 0:
            out[column, column] = 1.0
        else:
            b0, b1 = bits.copy(), bits.copy()
            b0[env_qubit] = 0
            b1[env_qubit] = 1
            row0 = b0[0] * 4 + b0[1] * 2 + b0[2]
            row1 = b1[0] * 4 + b1[1] * 2 + b1[2]
            out[row0, column] = rotation[0, bits[env_qubit]]
            out[row1, column] = rotation[1, bits[env_qubit]]
    return out


def deterministic_environment_unitary(seed: int = 5) -> np.ndarray:
    rng = np.random.default_rng(seed)
    matrix = rng.normal(size=(4, 4)) + 1j * rng.normal(size=(4, 4))
    q, r = np.linalg.qr(matrix)
    phases = np.diag(r) / np.abs(np.diag(r))
    return q @ np.diag(phases.conj())


def reduced_system(psi: np.ndarray) -> np.ndarray:
    branches = psi.reshape(2, 4)
    return branches @ branches.conj().T


def run_case(environment_unitary: np.ndarray, reverse_known_history: bool) -> tuple[float, float]:
    theta = np.pi / 2
    psi = np.zeros(8, dtype=complex)
    psi[0] = 1 / np.sqrt(2)  # |0>_S |00>_E
    psi[4] = 1 / np.sqrt(2)  # |1>_S |00>_E

    psi = controlled_ry_full(theta, 1) @ psi
    psi = controlled_ry_full(theta, 2) @ psi
    psi = np.kron(np.eye(2), environment_unitary) @ psi

    if reverse_known_history:
        psi = np.kron(np.eye(2), environment_unitary.conj().T) @ psi

    # Only E1 is accessible: erase its record, leave E2 untouched.
    psi = controlled_ry_full(-theta, 1) @ psi
    rho_s = reduced_system(psi)
    visibility = float(2 * abs(rho_s[0, 1]))
    purity = float(np.trace(rho_s @ rho_s).real)
    return visibility, purity


def main() -> None:
    identity = np.eye(4, dtype=complex)
    unknown_u = deterministic_environment_unitary(seed=5)

    baseline = run_case(identity, reverse_known_history=False)
    unknown = run_case(unknown_u, reverse_known_history=False)
    corrected = run_case(unknown_u, reverse_known_history=True)

    print("case,visibility,purity")
    print(f"no_environment_evolution,{baseline[0]:.12f},{baseline[1]:.12f}")
    print(f"unknown_environment_unitary,{unknown[0]:.12f},{unknown[1]:.12f}")
    print(f"known_and_reversed_history,{corrected[0]:.12f},{corrected[1]:.12f}")

    assert abs(baseline[0] - 1 / np.sqrt(2)) < 1e-12
    assert abs(corrected[0] - baseline[0]) < 1e-12
    assert unknown[0] < baseline[0] - 1e-3
    # A common unitary preserves the overlap of the full environment branches.
    print("PASS: known inverse restores the no-evolution partial-access baseline.")
    print("PASS: unknown internal evolution changes partial-access recovery.")
    print("NOTE: full-environment branch overlap is invariant under common U_E.")


if __name__ == "__main__":
    main()
