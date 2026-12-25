#!/usr/bin/env python3
"""Omega Physics v8: environment noise, partial access, and recovery error.

Finite exact density-matrix simulation for one system qubit and N environment
qubits. The system starts in |+>; each environment qubit starts in |0>.
A controlled-Ry(theta) writes a partially distinguishable record.

Three mechanisms are varied separately:
  1. environment bit-flip or depolarizing noise after record formation;
  2. partial access (only the first k environment qubits are uncomputed);
  3. imperfect inverse rotation, with residual angle error delta.

This is an ideal finite-dimensional model, not a realistic thermal bath.
"""
from __future__ import annotations
import argparse
import math
import numpy as np

I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.diag([1, -1]).astype(complex)


def ry(angle: float) -> np.ndarray:
    c, s = math.cos(angle / 2), math.sin(angle / 2)
    return np.array([[c, -s], [s, c]], dtype=complex)


def apply_full_unitary(rho: np.ndarray, unitary: np.ndarray) -> np.ndarray:
    return unitary @ rho @ unitary.conj().T


def controlled_ry(theta: float, env_index: int, n_qubits: int) -> np.ndarray:
    """Controlled-Ry, control qubit 0, target env_index; big-endian basis."""
    dim = 2 ** n_qubits
    out = np.zeros((dim, dim), dtype=complex)
    rotation = ry(theta)
    for col in range(dim):
        bits = [(col >> (n_qubits - 1 - q)) & 1 for q in range(n_qubits)]
        if bits[0] == 0:
            out[col, col] = 1.0
            continue
        for target_out in (0, 1):
            new_bits = bits.copy()
            new_bits[env_index] = target_out
            row = sum(bit << (n_qubits - 1 - q)
                      for q, bit in enumerate(new_bits))
            out[row, col] = rotation[target_out, bits[env_index]]
    return out


def embed_one_qubit(operator: np.ndarray, target: int, n_qubits: int) -> np.ndarray:
    """Embed a one-qubit operator into a full register."""
    dim = 2 ** n_qubits
    full = np.zeros((dim, dim), dtype=complex)
    for col in range(dim):
        bits = [(col >> (n_qubits - 1 - q)) & 1 for q in range(n_qubits)]
        for new_bit in (0, 1):
            new_bits = bits.copy()
            new_bits[target] = new_bit
            row = sum(bit << (n_qubits - 1 - q)
                      for q, bit in enumerate(new_bits))
            full[row, col] = operator[new_bit, bits[target]]
    return full


def apply_channel(rho: np.ndarray, kraus: list[np.ndarray],
                  target: int, n_qubits: int) -> np.ndarray:
    out = np.zeros_like(rho)
    for operator in kraus:
        full = embed_one_qubit(operator, target, n_qubits)
        out += full @ rho @ full.conj().T
    return out


def partial_trace_environment(rho: np.ndarray, n_env: int) -> np.ndarray:
    dim_env = 2 ** n_env
    reduced = np.zeros((2, 2), dtype=complex)
    for s in range(2):
        for sp in range(2):
            for env in range(dim_env):
                reduced[s, sp] += rho[s * dim_env + env,
                                      sp * dim_env + env]
    return reduced


def simulate(n_env: int, theta: float, accessible: int,
             bitflip_p: float = 0.0, depolarizing_p: float = 0.0,
             recovery_error: float = 0.0) -> tuple[float, float, np.ndarray]:
    if n_env < 1 or not 0 <= accessible <= n_env:
        raise ValueError("Require n_env >= 1 and 0 <= accessible <= n_env")
    if not 0 <= bitflip_p <= 1 or not 0 <= depolarizing_p <= 1:
        raise ValueError("Noise probabilities must lie in [0, 1]")

    n_qubits = n_env + 1
    dim = 2 ** n_qubits
    state = np.zeros(dim, dtype=complex)
    state[0] = 1 / math.sqrt(2)              # |0>|00...0>
    state[2 ** n_env] = 1 / math.sqrt(2)     # |1>|00...0>
    rho = np.outer(state, state.conj())

    # Write N records.
    for env in range(1, n_env + 1):
        rho = apply_full_unitary(
            rho, controlled_ry(theta, env, n_qubits))

    # Apply environment noise independently to each ancilla.
    for env in range(1, n_env + 1):
        if bitflip_p:
            rho = apply_channel(
                rho, [math.sqrt(1-bitflip_p) * I2,
                      math.sqrt(bitflip_p) * X], env, n_qubits)
        if depolarizing_p:
            rho = apply_channel(
                rho, [math.sqrt(1-depolarizing_p) * I2,
                      math.sqrt(depolarizing_p/3) * X,
                      math.sqrt(depolarizing_p/3) * Y,
                      math.sqrt(depolarizing_p/3) * Z], env, n_qubits)

    # Erase only accessible records; delta models inverse-angle error.
    for env in range(1, accessible + 1):
        rho = apply_full_unitary(
            rho, controlled_ry(-theta + recovery_error, env, n_qubits))

    reduced = partial_trace_environment(rho, n_env)
    visibility = 2 * abs(reduced[0, 1])
    purity = float(np.trace(reduced @ reduced).real)
    return float(visibility), purity, reduced


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=2)
    args = parser.parse_args()
    n = args.n
    theta = math.pi / 2
    print(f"Omega Physics v8; N={n}; theta=pi/2")
    print("channel,p,k,visibility,purity")
    for channel in ("clean", "bitflip", "depolarizing"):
        for p in (0.0, 0.05, 0.20):
            for k in range(n + 1):
                kw = {"bitflip_p": p} if channel == "bitflip" else {}
                if channel == "depolarizing":
                    kw = {"depolarizing_p": p}
                if channel == "clean":
                    kw = {}
                v, purity, _ = simulate(n, theta, k, **kw)
                print(f"{channel},{p:.2f},{k},{v:.9f},{purity:.9f}")

    print("recovery-angle-error,delta,visibility,purity")
    for delta in (0.0, 0.1, 0.3):
        v, purity, _ = simulate(n, theta, n, recovery_error=delta)
        print(f"recovery,{delta:.2f},{v:.9f},{purity:.9f}")

    # Controls: no record, perfect erasure, orthogonal unreversed record.
    assert abs(simulate(n, 0.0, 0)[0] - 1.0) < 1e-10
    assert abs(simulate(n, theta, n)[0] - 1.0) < 1e-10
    assert abs(simulate(n, math.pi, 0)[0]) < 1e-10
    # Independent channel and recovery-error sanity checks for N=2.
    if n == 2:
        assert abs(simulate(2, theta, 2, bitflip_p=0.05)[0] - 0.9025) < 1e-10
        assert abs(simulate(2, theta, 2, depolarizing_p=0.05)[0]
                   - (1 - 2*0.05/3)**2) < 1e-10
        assert abs(simulate(2, theta, 2, recovery_error=0.1)[0]
                   - math.cos(0.1/2)**2) < 1e-10
    print("PASS: limiting controls and analytic channel checks.")


if __name__ == "__main__":
    main()
