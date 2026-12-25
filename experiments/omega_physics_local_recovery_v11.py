#!/usr/bin/env python3
"""Omega Physics v11: local recovery with an inaccessible environment fragment.

S starts in |+>. Its record is written only to E1 by controlled-Ry(theta).
E1 and E2 then interact through an isotropic Heisenberg Hamiltonian.
Only E1 is accessible for recovery; E2 remains inaccessible.

We compare:
1) no recovery,
2) the fixed inverse of the original S-E1 record operation,
3) the theoretical optimal overlap attainable by a controlled operation
   on accessible E1, bounded by root fidelity of the two conditional E2 states.
"""
from __future__ import annotations
import math
import numpy as np

I = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.diag([1, -1]).astype(complex)


def ry(theta: float) -> np.ndarray:
    return np.array([[math.cos(theta / 2), -math.sin(theta / 2)],
                     [math.sin(theta / 2), math.cos(theta / 2)]],
                    dtype=complex)


def controlled_ry_on_e1(theta: float) -> np.ndarray:
    # Qubit order: S, E1, E2. Computational basis |S E1 E2>.
    out = np.zeros((8, 8), dtype=complex)
    r = ry(theta)
    for col in range(8):
        s, e1, e2 = (col >> 2) & 1, (col >> 1) & 1, col & 1
        if s == 0:
            out[col, col] = 1
        else:
            for target_bit in (0, 1):
                row = 4 + 2 * target_bit + e2
                out[row, col] = r[target_bit, e1]
    return out


def heisenberg_environment(J: float) -> np.ndarray:
    # H_E = J/4 (X1 X2 + Y1 Y2 + Z1 Z2), with hbar = 1.
    return J / 4 * (np.kron(X, X) + np.kron(Y, Y) + np.kron(Z, Z))


def unitary_from_hamiltonian(H: np.ndarray, duration: float) -> np.ndarray:
    eigenvalues, eigenvectors = np.linalg.eigh(H)
    return (eigenvectors * np.exp(-1j * eigenvalues * duration)) @ eigenvectors.conj().T


def partial_trace_to_e2(rho_env: np.ndarray) -> np.ndarray:
    # Environment basis |E1 E2>; trace out E1.
    out = np.zeros((2, 2), dtype=complex)
    for e2 in range(2):
        for e2p in range(2):
            for e1 in range(2):
                out[e2, e2p] += rho_env[2 * e1 + e2, 2 * e1 + e2p]
    return out


def root_fidelity(rho: np.ndarray, sigma: np.ndarray) -> float:
    # F_root = Tr sqrt(sqrt(rho) sigma sqrt(rho)).
    w, v = np.linalg.eigh(rho)
    sqrt_rho = (v * np.sqrt(np.clip(w, 0, None))) @ v.conj().T
    middle = sqrt_rho @ sigma @ sqrt_rho
    return float(np.sqrt(np.clip(np.linalg.eigvalsh(middle), 0, None)).sum())


def experiment(theta: float, J: float, duration: float) -> dict[str, float]:
    # Conditional environment branches after recording only in E1.
    e0 = np.array([1, 0, 0, 0], dtype=complex)
    e1 = np.kron(ry(theta)[:, 0], np.array([1, 0], dtype=complex))

    U = unitary_from_hamiltonian(heisenberg_environment(J), duration)
    f0, f1 = U @ e0, U @ e1

    no_recovery = abs(np.vdot(f0, f1))

    # Apply the known inverse of the original controlled record operation
    # to E1, conditioned on S=1. E2 is not touched.
    inverse_on_e1 = np.kron(ry(-theta), np.eye(2, dtype=complex))
    fixed_recovery = abs(np.vdot(f0, inverse_on_e1 @ f1))

    rho_e2_0 = partial_trace_to_e2(np.outer(f0, f0.conj()))
    rho_e2_1 = partial_trace_to_e2(np.outer(f1, f1.conj()))
    optimal_local_bound = root_fidelity(rho_e2_0, rho_e2_1)

    return {
        "no_recovery_visibility": float(no_recovery),
        "fixed_E1_recovery_visibility": float(fixed_recovery),
        "optimal_E1_recovery_bound": optimal_local_bound,
        "E2_state_distance": float(np.linalg.norm(rho_e2_0 - rho_e2_1)),
    }


def main() -> None:
    theta, J = math.pi / 2, 1.0
    print("Omega Physics v11: theta=pi/2, J=1, hbar=1")
    print("duration,no_recovery,fixed_E1_recovery,optimal_E1_bound,E2_distance")
    for t in np.linspace(0, math.pi, 9):
        r = experiment(theta, J, float(t))
        print(f"{t:.6f},{r['no_recovery_visibility']:.9f},"
              f"{r['fixed_E1_recovery_visibility']:.9f},"
              f"{r['optimal_E1_recovery_bound']:.9f},"
              f"{r['E2_state_distance']:.9f}")

    zero = experiment(theta, J, 0.0)
    long = experiment(theta, J, math.pi)
    assert abs(zero["fixed_E1_recovery_visibility"] - 1.0) < 1e-10
    assert abs(long["fixed_E1_recovery_visibility"] - 0.5) < 1e-10
    assert abs(long["optimal_E1_recovery_bound"] - 1 / math.sqrt(2)) < 1e-10
    assert abs(long["no_recovery_visibility"] - 1 / math.sqrt(2)) < 1e-10
    print("PASS: no-evolution recovery control.")
    print("PASS: inaccessible E2 limits recovery after environment spreading.")
    print("PASS: fixed recovery does not exceed the E2 root-fidelity bound.")


if __name__ == "__main__":
    main()
