#!/usr/bin/env python3
"""Omega Physics v10: Heisenberg-coupled environment and history reversal.

Three qubits: S (system), E1 and E2 (environment).
S starts in |+>; E1,E2 start in |00>.
A controlled-Ry(theta) writes a record into E1.
E1 and E2 then interact through an isotropic Heisenberg Hamiltonian:
H_E = J/4 (X1 X2 + Y1 Y2 + Z1 Z2).

We compare:
1) no reversal of environment evolution;
2) exact reversal using the true J and duration;
3) reversal using an estimated J (model mismatch).

The final controlled-Ry(-theta) attempts to erase the original record.
All operations are simulated as exact finite-dimensional unitary matrices.
Only NumPy is required.
"""
import math
import numpy as np

I = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.diag([1, -1]).astype(complex)


def kron3(a, b, c):
    return np.kron(np.kron(a, b), c)


def ry(theta):
    return np.array([
        [math.cos(theta / 2), -math.sin(theta / 2)],
        [math.sin(theta / 2),  math.cos(theta / 2)]
    ], dtype=complex)


def controlled_ry(theta):
    """Controlled by S (qubit 0), acting on E1 (qubit 1)."""
    u = np.zeros((8, 8), dtype=complex)
    r = ry(theta)
    for col in range(8):
        system = (col >> 2) & 1
        e1 = (col >> 1) & 1
        e2 = col & 1
        if system == 0:
            u[col, col] = 1
        else:
            for out_e1 in (0, 1):
                row = 4 + 2 * out_e1 + e2
                u[row, col] = r[out_e1, e1]
    return u


def heisenberg_environment(j):
    return (j / 4) * (
        kron3(I, X, X) + kron3(I, Y, Y) + kron3(I, Z, Z)
    )


def unitary_from_hermitian(h, duration):
    eigenvalues, eigenvectors = np.linalg.eigh(h)
    return (eigenvectors * np.exp(-1j * eigenvalues * duration)) @ eigenvectors.conj().T


def reduced_system_state(rho):
    reduced = np.zeros((2, 2), dtype=complex)
    for s in range(2):
        for sp in range(2):
            for env in range(4):
                reduced[s, sp] += rho[4*s + env, 4*sp + env]
    return reduced


def simulate(j_true, duration, j_est=None, theta=math.pi/2, reverse=True):
    if j_est is None:
        j_est = j_true

    psi = np.zeros(8, dtype=complex)
    psi[0] = 1 / math.sqrt(2)  # |0>|00>
    psi[4] = 1 / math.sqrt(2)  # |1>|00>
    rho = np.outer(psi, psi.conj())

    write_record = controlled_ry(theta)
    rho = write_record @ rho @ write_record.conj().T

    u_env = unitary_from_hermitian(heisenberg_environment(j_true), duration)
    rho = u_env @ rho @ u_env.conj().T

    if reverse:
        undo_env = unitary_from_hermitian(heisenberg_environment(j_est), -duration)
        rho = undo_env @ rho @ undo_env.conj().T

    erase_record = controlled_ry(-theta)
    rho = erase_record @ rho @ erase_record.conj().T

    reduced = reduced_system_state(rho)
    visibility = 2 * abs(reduced[0, 1])
    purity = float(np.trace(reduced @ reduced).real)
    return float(visibility), purity


def main():
    j = 1.0
    theta = math.pi / 2
    durations = [0, math.pi/8, math.pi/4, math.pi/2, math.pi]

    print("Omega Physics v10: Heisenberg-coupled environment")
    print("duration,no_inverse,exact_inverse")
    for t in durations:
        no_inv = simulate(j, t, reverse=False)[0]
        exact = simulate(j, t, reverse=True)[0]
        print(f"{t:.9f},{no_inv:.9f},{exact:.9f}")
        assert abs(exact - 1.0) < 1e-10

    t = math.pi / 2
    print("j_est_over_j,visibility,purity")
    for ratio in [1.0, 0.9, 0.75, 0.5, 0.0]:
        visibility, purity = simulate(j, t, j_est=j*ratio)
        print(f"{ratio:.2f},{visibility:.9f},{purity:.9f}")

    # A zero-duration interaction is a null control.
    assert abs(simulate(j, 0, reverse=False)[0] - 1.0) < 1e-10
    # Exact knowledge and exact reversal recover the initial coherence.
    assert abs(simulate(j, math.pi/2, j_est=j)[0] - 1.0) < 1e-10
    # Deliberately wrong coupling must not outperform exact reversal here.
    wrong = simulate(j, math.pi/2, j_est=0.0)[0]
    assert wrong < 1.0
    print("PASS: null control, exact reversal, and model-mismatch checks.")


if __name__ == "__main__":
    main()
