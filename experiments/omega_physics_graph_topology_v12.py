#!/usr/bin/env python3
"""Omega Physics v12: graph topology and local recovery.

S is a system qubit. Its record is written only to environment node E1.
The environment graph evolves under an isotropic Heisenberg Hamiltonian
on each listed edge. Only E1 is accessible for the fixed inverse record
operation; all other environment nodes remain inaccessible.

Qubit order: S, E1, E2, ...
"""
from __future__ import annotations
import math
import numpy as np

I = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.diag([1, -1]).astype(complex)


def kron_all(ops):
    out = ops[0]
    for op in ops[1:]:
        out = np.kron(out, op)
    return out


def ry(theta):
    return np.array([[math.cos(theta / 2), -math.sin(theta / 2)],
                     [math.sin(theta / 2), math.cos(theta / 2)]],
                    dtype=complex)


def controlled_ry_on_e1(theta, total_qubits):
    dim = 2 ** total_qubits
    out = np.zeros((dim, dim), dtype=complex)
    rotation = ry(theta)
    for col in range(dim):
        bits = [(col >> (total_qubits - 1 - q)) & 1
                for q in range(total_qubits)]
        if bits[0] == 0:
            out[col, col] = 1
        else:
            for target in (0, 1):
                new_bits = bits.copy()
                new_bits[1] = target
                row = sum(bit << (total_qubits - 1 - q)
                          for q, bit in enumerate(new_bits))
                out[row, col] = rotation[target, bits[1]]
    return out


def graph_hamiltonian(n, edges, coupling):
    h = np.zeros((2 ** n, 2 ** n), dtype=complex)
    for i, j in edges:
        for pauli in (X, Y, Z):
            ops = [I] * n
            ops[i] = pauli
            ops[j] = pauli
            h += coupling / 4 * kron_all(ops)
    return h


def unitary_from_hamiltonian(h, duration):
    values, vectors = np.linalg.eigh(h)
    return (vectors * np.exp(-1j * values * duration)) @ vectors.conj().T


def partial_trace(rho, keep, n):
    d_keep = 2 ** len(keep)
    out = np.zeros((d_keep, d_keep), dtype=complex)
    traced = [q for q in range(n) if q not in keep]
    for a in range(2 ** n):
        ba = [(a >> (n - 1 - q)) & 1 for q in range(n)]
        ka = sum(ba[q] << (len(keep) - 1 - x)
                 for x, q in enumerate(keep))
        for b in range(2 ** n):
            bb = [(b >> (n - 1 - q)) & 1 for q in range(n)]
            if any(ba[q] != bb[q] for q in traced):
                continue
            kb = sum(bb[q] << (len(keep) - 1 - x)
                     for x, q in enumerate(keep))
            out[ka, kb] += rho[a, b]
    return out


def root_fidelity(rho, sigma):
    values, vectors = np.linalg.eigh(rho)
    sqrt_rho = (vectors * np.sqrt(np.clip(values, 0, None))) @ vectors.conj().T
    middle = sqrt_rho @ sigma @ sqrt_rho
    return float(np.sqrt(np.clip(np.linalg.eigvalsh(middle), 0, None)).sum())


def simulate(n, edges, duration, theta=math.pi / 2, coupling=1.0):
    total = n + 1
    psi = np.zeros(2 ** total, dtype=complex)
    psi[0] = 1 / math.sqrt(2)
    psi[2 ** n] = 1 / math.sqrt(2)
    rho = np.outer(psi, psi.conj())

    record = controlled_ry_on_e1(theta, total)
    rho = record @ rho @ record.conj().T

    h = graph_hamiltonian(n, edges, coupling)
    env_u = unitary_from_hamiltonian(h, duration)
    full_u = np.kron(I, env_u)
    rho = full_u @ rho @ full_u.conj().T

    # Fixed recovery: reverse the original controlled record rotation on E1 only.
    inverse = controlled_ry_on_e1(-theta, total)
    rho = inverse @ rho @ inverse.conj().T
    rho_system = partial_trace(rho, [0], total)
    fixed_visibility = float(2 * abs(rho_system[0, 1]))

    # Conditional environment branch states before recovery.
    branch0 = np.zeros(2 ** n, dtype=complex)
    branch0[0] = 1
    branch1 = np.zeros(2 ** n, dtype=complex)
    branch1[0] = math.cos(theta / 2)
    branch1[2 ** (n - 1)] = math.sin(theta / 2)  # E1=1, other nodes=0
    f0, f1 = env_u @ branch0, env_u @ branch1

    # No-recovery visibility is the overlap of full environment branches.
    no_recovery = float(abs(np.vdot(f0, f1)))

    # E1 is accessible; trace it out to obtain the inaccessible remainder.
    inaccessible = list(range(1, n))
    if inaccessible:
        rho_rest_0 = partial_trace(np.outer(f0, f0.conj()), inaccessible, n)
        rho_rest_1 = partial_trace(np.outer(f1, f1.conj()), inaccessible, n)
        optimal_bound = root_fidelity(rho_rest_0, rho_rest_1)
    else:
        optimal_bound = 1.0

    return fixed_visibility, optimal_bound, no_recovery


def main():
    graphs = {
        "edge2": (2, [(0, 1)]),
        "chain3": (3, [(0, 1), (1, 2)]),
        "triangle3": (3, [(0, 1), (1, 2), (0, 2)]),
    }
    times = [0, math.pi/8, math.pi/4, math.pi/2, math.pi, 2*math.pi]
    print("graph,t,fixed_E1_visibility,optimal_E1_bound,no_recovery")
    for name, (n, edges) in graphs.items():
        for t in times:
            fixed, bound, no = simulate(n, edges, t)
            assert fixed <= bound + 1e-10
            print(f"{name},{t:.9f},{fixed:.9f},{bound:.9f},{no:.9f}")

    # Controls and a dense parameter sweep for the bound.
    for name, (n, edges) in graphs.items():
        start = simulate(n, edges, 0)
        assert abs(start[0] - 1) < 1e-10
        assert abs(start[1] - 1) < 1e-10
        for t in np.linspace(0, 2*math.pi, 101):
            fixed, bound, no = simulate(n, edges, float(t))
            assert fixed <= bound + 1e-9
            assert abs(no - 1/math.sqrt(2)) < 1e-9
    print("PASS: all topologies recover perfectly at t=0.")
    print("PASS: global environment overlap is invariant.")
    print("PASS: fixed E1 recovery never exceeds the inaccessible-state fidelity bound.")
    print("PASS: dense time sweep (101 points per topology).")


if __name__ == "__main__":
    main()
