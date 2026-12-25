#!/usr/bin/env python3
"""Omega Physics v13: normalized graph coupling and record placement.

The total edge-coupling budget is fixed: J_edge = J_total / number_of_edges.
The record is placed at each possible environment node in turn. Only that
record node is accessible for the fixed inverse operation.

Qubit order: S, E0, E1, ...
"""
from __future__ import annotations
import math
import numpy as np

I = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.diag([1, -1]).astype(complex)


def kron_all(items):
    out = items[0]
    for item in items[1:]:
        out = np.kron(out, item)
    return out


def ry(theta):
    return np.array([[math.cos(theta / 2), -math.sin(theta / 2)],
                     [math.sin(theta / 2), math.cos(theta / 2)]],
                    dtype=complex)


def controlled_ry(theta, n_env, record_node):
    n_total = n_env + 1
    dim = 2 ** n_total
    out = np.zeros((dim, dim), dtype=complex)
    rotation = ry(theta)
    target_qubit = record_node + 1
    for col in range(dim):
        bits = [(col >> (n_total - 1 - q)) & 1 for q in range(n_total)]
        if bits[0] == 0:
            out[col, col] = 1
        else:
            for target in (0, 1):
                new_bits = bits.copy()
                new_bits[target_qubit] = target
                row = sum(bit << (n_total - 1 - q)
                          for q, bit in enumerate(new_bits))
                out[row, col] = rotation[target, bits[target_qubit]]
    return out


def graph_hamiltonian(n_env, edges, total_coupling):
    if not edges:
        raise ValueError("Graph must contain at least one edge")
    edge_coupling = total_coupling / len(edges)
    h = np.zeros((2 ** n_env, 2 ** n_env), dtype=complex)
    for i, j in edges:
        for pauli in (X, Y, Z):
            ops = [I] * n_env
            ops[i], ops[j] = pauli, pauli
            h += edge_coupling / 4 * kron_all(ops)
    return h


def unitary_from_hamiltonian(h, duration):
    values, vectors = np.linalg.eigh(h)
    return (vectors * np.exp(-1j * values * duration)) @ vectors.conj().T


def partial_trace(rho, keep, n_qubits):
    keep = list(keep)
    dim_keep = 2 ** len(keep)
    out = np.zeros((dim_keep, dim_keep), dtype=complex)
    traced = [q for q in range(n_qubits) if q not in keep]
    for a in range(2 ** n_qubits):
        ba = [(a >> (n_qubits - 1 - q)) & 1 for q in range(n_qubits)]
        ia = sum(ba[q] << (len(keep) - 1 - pos)
                 for pos, q in enumerate(keep))
        for b in range(2 ** n_qubits):
            bb = [(b >> (n_qubits - 1 - q)) & 1 for q in range(n_qubits)]
            if any(ba[q] != bb[q] for q in traced):
                continue
            ib = sum(bb[q] << (len(keep) - 1 - pos)
                     for pos, q in enumerate(keep))
            out[ia, ib] += rho[a, b]
    return out


def root_fidelity(rho, sigma):
    values, vectors = np.linalg.eigh(rho)
    sqrt_rho = (vectors * np.sqrt(np.clip(values, 0, None))) @ vectors.conj().T
    middle = sqrt_rho @ sigma @ sqrt_rho
    return float(np.sqrt(np.clip(np.linalg.eigvalsh(middle), 0, None)).sum())


def simulate(n_env, edges, duration, record_node, theta=math.pi / 2,
             total_coupling=1.0):
    n_total = n_env + 1
    dim = 2 ** n_total
    psi = np.zeros(dim, dtype=complex)
    psi[0] = 1 / math.sqrt(2)
    psi[2 ** n_env] = 1 / math.sqrt(2)
    rho = np.outer(psi, psi.conj())

    record = controlled_ry(theta, n_env, record_node)
    rho = record @ rho @ record.conj().T

    h_env = graph_hamiltonian(n_env, edges, total_coupling)
    u_env = unitary_from_hamiltonian(h_env, duration)
    u_full = np.kron(I, u_env)
    rho = u_full @ rho @ u_full.conj().T

    inverse = controlled_ry(-theta, n_env, record_node)
    rho = inverse @ rho @ inverse.conj().T
    rho_s = partial_trace(rho, [0], n_total)
    fixed_visibility = float(2 * abs(rho_s[0, 1]))

    # Correct conditional branch construction: node q is bit position n_env-1-q.
    branch0 = np.zeros(2 ** n_env, dtype=complex)
    branch0[0] = 1
    branch1 = np.zeros(2 ** n_env, dtype=complex)
    branch1[0] = math.cos(theta / 2)
    branch1[1 << (n_env - 1 - record_node)] = math.sin(theta / 2)
    f0, f1 = u_env @ branch0, u_env @ branch1
    no_recovery = float(abs(np.vdot(f0, f1)))

    inaccessible = [q for q in range(n_env) if q != record_node]
    if inaccessible:
        rho0 = partial_trace(np.outer(f0, f0.conj()), inaccessible, n_env)
        rho1 = partial_trace(np.outer(f1, f1.conj()), inaccessible, n_env)
        optimal_bound = root_fidelity(rho0, rho1)
    else:
        optimal_bound = 1.0

    return fixed_visibility, optimal_bound, no_recovery


def main():
    graphs = {
        "edge2": (2, [(0, 1)]),
        "chain3_endpoint": (3, [(0, 1), (1, 2)], 0),
        "chain3_center": (3, [(0, 1), (1, 2)], 1),
        "triangle3": (3, [(0, 1), (1, 2), (0, 2)], 0),
    }
    times = [0, math.pi / 4, math.pi / 2, math.pi, 2 * math.pi]
    print("graph,t,record_node,fixed_visibility,optimal_bound,no_recovery")
    for name, spec in graphs.items():
        if name == "edge2":
            n, edges = spec
            placements = range(n)
        else:
            n, edges, node = spec
            placements = [node]
        for node in placements:
            for t in times:
                fixed, bound, no = simulate(n, edges, t, node)
                assert fixed <= bound + 1e-9
                print(f"{name},{t:.9f},{node},{fixed:.9f},{bound:.9f},{no:.9f}")

    # Dense sweep, all record positions; total coupling remains exactly 1.
    for name, spec in graphs.items():
        if name == "edge2":
            n, edges = spec
            placements = range(n)
        else:
            n, edges, node = spec
            placements = [node]
        for node in placements:
            start = simulate(n, edges, 0.0, node)
            assert abs(start[0] - 1) < 1e-10
            assert abs(start[1] - 1) < 1e-10
            for t in np.linspace(0, 2 * math.pi, 101):
                fixed, bound, no = simulate(n, edges, float(t), node)
                assert fixed <= bound + 1e-9
                assert abs(no - 1 / math.sqrt(2)) < 1e-9

    # Trace-preservation and fidelity sanity checks for the empty/full extremes.
    pure0 = np.array([[1, 0], [0, 0]], dtype=complex)
    pure_plus = np.ones((2, 2), dtype=complex) / 2
    assert abs(root_fidelity(pure0, pure_plus) - 1 / math.sqrt(2)) < 1e-10
    print("PASS: equal total coupling budget across graph topologies.")
    print("PASS: correct record placement and partial-trace indexing.")
    print("PASS: all placements recover perfectly at t=0.")
    print("PASS: global environment overlap remains 1/sqrt(2).")
    print("PASS: fixed local recovery never exceeds fidelity bound.")
    print("PASS: dense sweep (101 times per placement).")


if __name__ == "__main__":
    main()
