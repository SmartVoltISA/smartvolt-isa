#!/usr/bin/env python3
"""Omega Physics v15: robustness at 5-6 environment nodes.

Fixed total coupling sum(w_e)=1; random connected graphs; uniform and
heterogeneous positive weights; all record placements; Heisenberg model
and Ising ZZ negative/control model. NumPy only.
"""
from __future__ import annotations
import itertools
import math
import numpy as np

I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.diag([1, -1]).astype(complex)
THETA = math.pi / 2
TIMES = np.linspace(0, 2 * math.pi, 41)


def kron_all(items):
    out = items[0]
    for item in items[1:]:
        out = np.kron(out, item)
    return out


def ry(theta):
    return np.array([[math.cos(theta / 2), -math.sin(theta / 2)],
                     [math.sin(theta / 2), math.cos(theta / 2)]], complex)


def apply_one_qubit(vector, n, node, gate):
    tensor = vector.reshape([2] * n)
    tensor = np.moveaxis(tensor, node, 0)
    tensor = (gate @ tensor.reshape(2, -1)).reshape([2] + [2] * (n - 1))
    return np.moveaxis(tensor, 0, node).reshape(-1)


def graph_hamiltonian(n, edges, weights, kind="heisenberg"):
    h = np.zeros((2 ** n, 2 ** n), complex)
    terms = (X, Y, Z) if kind == "heisenberg" else (Z,)
    for (i, j), weight in zip(edges, weights):
        for pauli in terms:
            ops = [I2] * n
            ops[i], ops[j] = pauli, pauli
            h += weight / 4 * kron_all(ops)
    return h


def partial_trace_pure(vector, n, keep):
    rest = [q for q in range(n) if q not in keep]
    matrix = np.transpose(vector.reshape([2] * n), list(keep) + rest)
    matrix = matrix.reshape(2 ** len(keep), -1)
    return matrix @ matrix.conj().T


def root_fidelity(rho, sigma):
    values, vectors = np.linalg.eigh(rho)
    sqrt_rho = (vectors * np.sqrt(np.clip(values, 0, None))) @ vectors.conj().T
    middle = sqrt_rho @ sigma @ sqrt_rho
    return float(np.sqrt(np.clip(np.linalg.eigvalsh(middle), 0, None)).sum())


def simulate_graph(n, edges, weights, kind="heisenberg"):
    h = graph_hamiltonian(n, edges, weights, kind)
    values, vectors = np.linalg.eigh(h)
    placements = []
    for node in range(n):
        branch0 = np.zeros(2 ** n, complex)
        branch0[0] = 1
        branch1 = np.zeros(2 ** n, complex)
        branch1[0] = math.cos(THETA / 2)
        branch1[1 << (n - 1 - node)] = math.sin(THETA / 2)
        coeff0 = vectors.conj().T @ branch0
        coeff1 = vectors.conj().T @ branch1
        inaccessible = [q for q in range(n) if q != node]
        visibility, bounds = [], []
        for time in TIMES:
            phase = np.exp(-1j * values * time)
            f0 = vectors @ (phase * coeff0)
            f1 = vectors @ (phase * coeff1)
            recovered = apply_one_qubit(f1, n, node, ry(-THETA))
            visibility.append(abs(np.vdot(f0, recovered)))
            rho0 = partial_trace_pure(f0, n, inaccessible)
            rho1 = partial_trace_pure(f1, n, inaccessible)
            bounds.append(root_fidelity(rho0, rho1))
        placements.append((np.asarray(visibility), np.asarray(bounds)))
    return placements


def connected(n, edges):
    reached = {0}
    changed = True
    while changed:
        changed = False
        for i, j in edges:
            if i in reached and j not in reached:
                reached.add(j); changed = True
            if j in reached and i not in reached:
                reached.add(i); changed = True
    return len(reached) == n


def random_graph(n, seed, edge_count, weight_mode):
    rng = np.random.default_rng(seed)
    possible = list(itertools.combinations(range(n), 2))
    while True:
        selected = rng.choice(len(possible), size=edge_count, replace=False)
        edges = [possible[i] for i in selected]
        if connected(n, edges):
            break
    if weight_mode == "uniform":
        weights = np.ones(edge_count) / edge_count
    elif weight_mode == "heterogeneous":
        weights = rng.dirichlet(np.full(edge_count, 0.35))
    else:
        raise ValueError(weight_mode)
    return edges, weights


def summarize(placements):
    means = np.asarray([v.mean() for v, _ in placements])
    minima = np.asarray([v.min() for v, _ in placements])
    bound_means = np.asarray([b.mean() for _, b in placements])
    return float(means.mean()), float(means.std(ddof=1)), float(minima.mean()), float(bound_means.mean())


def main():
    print("n,weight_mode,seed,model,mean_visibility,placement_sd,mean_time_minimum,mean_bound")
    for n in (5, 6):
        edge_count = n + 1
        for mode in ("uniform", "heterogeneous"):
            for seed0 in (1501, 1502, 1503):
                seed = seed0 + n * 100
                edges, weights = random_graph(n, seed, edge_count, mode)
                assert abs(float(np.sum(weights)) - 1.0) < 1e-12
                for model in ("heisenberg", "ising_zz"):
                    placements = simulate_graph(n, edges, weights, model)
                    mean, sd, mean_min, bound = summarize(placements)
                    assert all(abs(v[0] - 1.0) < 1e-10 for v, _ in placements)
                    assert all(np.all(v <= b + 1e-9) for v, b in placements)
                    print(f"{n},{mode},{seed0},{model},{mean:.9f},{sd:.9f},{mean_min:.9f},{bound:.9f}")
    print("PASS: all graph weight sums equal 1.")
    print("PASS: all placements recover perfectly at t=0.")
    print("PASS: fixed local recovery never exceeds the inaccessible-state fidelity bound.")
    print("PASS: Heisenberg and Ising ZZ models evaluated on identical graph instances.")


if __name__ == "__main__":
    main()
