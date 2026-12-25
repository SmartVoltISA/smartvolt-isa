#!/usr/bin/env python3
"""Omega Physics v7: partial distinguishability and gradual coherence recovery.

A system qubit S starts in |+>. Each environment qubit starts in |0>.
A controlled-Ry(theta) correlates S=1 with |e_theta> while S=0 leaves
the environment in |0>. The record overlap is gamma = cos(theta/2).

Reversing the controlled interaction on k of N environment qubits erases
those k records. The remaining N-k records multiply system coherence by
gamma**(N-k). This is a finite, ideal, closed-system model.
"""
from __future__ import annotations
import math
import numpy as np


def reduced_system_state(n: int, k: int, theta: float) -> np.ndarray:
    if not (0 <= k <= n):
        raise ValueError("k must be between 0 and n")
    if n < 1:
        raise ValueError("n must be at least 1")
    e = np.array([math.cos(theta / 2), math.sin(theta / 2)], dtype=complex)
    zero = np.array([1.0, 0.0], dtype=complex)

    # Conditional environment states after reversing the first k records.
    env_if_s0 = zero.copy()
    env_if_s1 = (zero if k > 0 else e).copy()
    for j in range(1, n):
        env_if_s0 = np.kron(env_if_s0, zero)
        env_if_s1 = np.kron(env_if_s1, zero if j < k else e)

    psi = np.concatenate((env_if_s0, env_if_s1)) / math.sqrt(2)
    amplitudes = psi.reshape(2, -1)
    return amplitudes @ amplitudes.conj().T


def analytic_visibility(n: int, k: int, theta: float) -> float:
    return abs(math.cos(theta / 2)) ** (n - k)


def main() -> None:
    n = 4
    angles = [0, math.pi / 3, math.pi / 2, 2 * math.pi / 3, math.pi]
    print("Omega Physics v7: N=4")
    print("theta_deg,k,visibility,purity")
    for theta in angles:
        for k in range(n + 1):
            rho = reduced_system_state(n, k, theta)
            visibility = 2 * abs(rho[0, 1])
            purity = float(np.trace(rho @ rho).real)
            predicted = analytic_visibility(n, k, theta)
            assert abs(visibility - predicted) < 1e-12
            assert abs(purity - (1 + predicted**2) / 2) < 1e-12
            print(f"{math.degrees(theta):.0f},{k},{visibility:.9f},{purity:.9f}")

    # Boundary controls: no record and fully distinguishable record.
    assert abs(analytic_visibility(4, 0, 0) - 1.0) < 1e-12
    assert abs(analytic_visibility(4, 0, math.pi)) < 1e-12
    assert abs(analytic_visibility(4, 4, math.pi) - 1.0) < 1e-12
    print("PASS: numerical partial-trace results match analytic formula.")
    print("PASS: no-record, orthogonal-record, and full-uncompute controls.")


if __name__ == "__main__":
    main()
