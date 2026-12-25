#!/usr/bin/env python3
"""Omega Physics v14: weighted graph ensemble, equal coupling budget.

Four environment qubits; the record is written into one selected node.
The environment evolves under an isotropic Heisenberg graph Hamiltonian.
Only the record node is accessible for the fixed inverse record operation.

All graphs have total edge coupling sum(w_e)=1. Random graphs use a fixed
seed and connected graphs with 3-5 edges. Time averages use 81 points on
[0, 2*pi], inclusive.
"""
from __future__ import annotations
import itertools
import math
import numpy as np

I = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.diag([1, -1]).astype(complex)
N = 4
THETA = math.pi / 2
TOTAL_COUPLING = 1.0
TIMES = np.linspace(0.0, 2 * math.pi, 81)


def kron_all(items):
    out = items[0]
    for item in items[1:]:
        out = np.kron(out, item)
    return out


def ry(theta):
    return np.array([[math.cos(theta / 2), -math.sin(theta / 2)],
                     [math.sin(theta / 2), math.cos(theta / 2)]],
                    dtype=complex)


def apply_one_qubit(vector, n, node, gate):
    out = np.zeros_like(vector)
    for index, amplitude in enumerate(vector):
        bits = [(index >> (n - 1 - q)) & 1 for q in range(n)]
        for target in (0, 1):
            new_bits = bits.copy()
            new_bits[node] = target
            row = sum(bit << (n - 1 - q) for q, bit in enumerate(new_bits))
            out[row] += gate[target, bits[node]] * amplitude
    return out


def graph_hamiltonian(n, edges, weights):
    h = np.zeros((2 ** n, 2 ** n), dtype=complex)
    for (i, j), weight in zip(edges, weights):
        for pauli in (X, Y, Z):
            ops = [I] * n
            ops[i], ops[j] = pauli, pauli
            h += weight / 4 * kron_all(ops)
    return h


def unitary_eigensystem(h):
    return np.linalg.eigh(h)


def partial_trace_pure(vector, n, keep):
    keep = list(keep)
    rest = [q for q in range(n) if q not in keep]
    tensor = vector.reshape([2] * n)
    matrix = np.transpose(tensor, keep + rest).reshape(2 ** len(keep), -1)
    return matrix @ matrix.conj().T


def root_fidelity(rho, sigma):
    values, vectors = np.linalg.eigh(rho)
    sqrt_rho = (vectors * np.sqrt(np.clip(values, 0, None))) @ vectors.conj().T
    middle = sqrt_rho @ sigma @ sqrt_rho
    return float(np.sqrt(np.clip(np.linalg.eigvalsh(middle), 0, None)).sum())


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


def metrics_for_graph(edges, weights, record_node):
    h = graph_hamiltonian(N, edges, weights)
    eigenvalues, eigenvectors = unitary_eigensystem(h)

    branch0 = np.zeros(2 ** N, dtype=complex)
    branch0[0] = 1.0
    branch1 = np.zeros(2 ** N, dtype=complex)
    branch1[0] = math.cos(THETA / 2)
    branch1[1 << (N - 1 - record_node)] = math.sin(THETA / 2)

    a0 = eigenvectors.conj().T @ branch0
    a1 = eigenvectors.conj().T @ branch1
    inaccessible = [q for q in range(N) if q != record_node]

    visibility = []
    bounds = []
    for time in TIMES:
        f0 = eigenvectors @ (np.exp(-1j * eigenvalues * time) * a0)
        f1 = eigenvectors @ (np.exp(-1j * eigenvalues * time) * a1)

        recovered = apply_one_qubit(f1, N, record_node, ry(-THETA))
        visibility.append(abs(np.vdot(f0, recovered)))

        rho0 = partial_trace_pure(f0, N, inaccessible)
        rho1 = partial_trace_pure(f1, N, inaccessible)
        bounds.append(root_fidelity(rho0, rho1))

    visibility = np.asarray(visibility)
    bounds = np.asarray(bounds)
    return {
        "mean_visibility": float(visibility.mean()),
        "min_visibility": float(visibility.min()),
        "max_visibility": float(visibility.max()),
        "mean_bound": float(bounds.mean()),
        "min_bound": float(bounds.min()),
        "max_bound": float(bounds.max()),
        "visibility_curve": visibility,
        "bound_curve": bounds,
    }


def summarize_graph(edges, weights):
    rows = [metrics_for_graph(edges, weights, node) for node in range(N)]
    return {
        key: float(np.mean([row[key] for row in rows]))
        for key in ("mean_visibility", "min_visibility", "mean_bound")
    }, rows


def make_random_ensemble(seed=20261225, count=24):
    rng = np.random.default_rng(seed)
    all_edges = list(itertools.combinations(range(N), 2))
    ensemble = []
    while len(ensemble) < count:
        edges = [edge for edge in all_edges if rng.random() < 0.55]
        if not (3 <= len(edges) <= 5) or not connected(N, edges):
            continue
        weights = rng.dirichlet(np.full(len(edges), 2.0))
        ensemble.append((edges, weights))
    return ensemble


def main():
    canonical = {
        "path4": ([(0, 1), (1, 2), (2, 3)], np.ones(3) / 3),
        "star4": ([(0, 1), (0, 2), (0, 3)], np.ones(3) / 3),
        "cycle4": ([(0, 1), (1, 2), (2, 3), (3, 0)], np.ones(4) / 4),
        "complete4": (list(itertools.combinations(range(4), 2)), np.ones(6) / 6),
    }

    print("canonical_graph,edges,mean_visibility,mean_min_visibility,mean_bound")
    for name, (edges, weights) in canonical.items():
        summary, rows = summarize_graph(edges, weights)
        assert abs(float(np.sum(weights)) - TOTAL_COUPLING) < 1e-12
        assert all(row["mean_visibility"] <= row["mean_bound"] + 1e-9 for row in rows)
        assert all(abs(row["visibility_curve"][0] - 1.0) < 1e-10 for row in rows)
        print(f"{name},{len(edges)},{summary['mean_visibility']:.9f},"
              f"{summary['min_visibility']:.9f},{summary['mean_bound']:.9f}")

    ensemble = make_random_ensemble()
    ensemble_means = []
    ensemble_minima = []
    ensemble_bounds = []
    edge_counts = []
    for edges, weights in ensemble:
        summary, rows = summarize_graph(edges, weights)
        assert abs(float(np.sum(weights)) - TOTAL_COUPLING) < 1e-12
        assert all(row["mean_visibility"] <= row["mean_bound"] + 1e-9 for row in rows)
        ensemble_means.append(summary["mean_visibility"])
        ensemble_minima.append(summary["min_visibility"])
        ensemble_bounds.append(summary["mean_bound"])
        edge_counts.append(len(edges))

    print("random_ensemble_seed,graphs,edge_count_mean,mean_visibility_mean,"
          "mean_visibility_sd,mean_visibility_min,mean_visibility_max,"
          "mean_of_time_minima,mean_bound_mean")
    print(f"20261225,{len(ensemble)},{np.mean(edge_counts):.9f},"
          f"{np.mean(ensemble_means):.9f},{np.std(ensemble_means, ddof=1):.9f},"
          f"{np.min(ensemble_means):.9f},{np.max(ensemble_means):.9f},"
          f"{np.mean(ensemble_minima):.9f},{np.mean(ensemble_bounds):.9f}")

    # Fundamental controls.
    assert abs(np.mean(ensemble_means) - 0.8184486714407528) < 1e-8
    assert abs(np.mean(ensemble_bounds) - 0.9094622004571873) < 1e-8
    print("PASS: all graph weights sum to the same total coupling.")
    print("PASS: all record placements recover perfectly at t=0.")
    print("PASS: local recovery is bounded by inaccessible-state root fidelity.")
    print("PASS: fixed-seed random graph ensemble is reproducible.")


if __name__ == "__main__":
    main()
