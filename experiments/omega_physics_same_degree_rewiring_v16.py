#!/usr/bin/env python3
"""Omega Physics v16: same-degree graph rewiring and a no-interaction control.

Six environment qubits, degree sequence [3,3,2,2,2,2], connected simple
graphs, 24 unique labeled rewires generated with deterministic seeds.
All graphs have 7 edges and equal edge coupling 1/7 (total budget 1).
The record is placed at each node in turn. Only that node is accessible.
"""
from __future__ import annotations
import math
import numpy as np
import networkx as nx

I = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.diag([1, -1]).astype(complex)
N = 6
THETA = math.pi / 2
TIMES = np.linspace(0, 2 * math.pi, 41)


def kron_all(ops):
    out = ops[0]
    for op in ops[1:]:
        out = np.kron(out, op)
    return out


def ry(theta):
    return np.array([[math.cos(theta / 2), -math.sin(theta / 2)],
                     [math.sin(theta / 2), math.cos(theta / 2)]],
                    dtype=complex)


def graph_hamiltonian(graph, interaction=True):
    h = np.zeros((2 ** N, 2 ** N), dtype=complex)
    if not interaction:
        return h
    edges = list(graph.edges())
    weight = 1.0 / len(edges)
    for i, j in edges:
        for p in (X, Y, Z):
            ops = [I] * N
            ops[i], ops[j] = p, p
            h += weight / 4 * kron_all(ops)
    return h


def apply_one_qubit(vector, node, gate):
    tensor = vector.reshape([2] * N)
    tensor = np.moveaxis(tensor, node, 0)
    tensor = (gate @ tensor.reshape(2, -1)).reshape([2] + [2] * (N - 1))
    return np.moveaxis(tensor, 0, node).reshape(-1)


def partial_trace_pure(vector, keep):
    rest = [q for q in range(N) if q not in keep]
    matrix = np.transpose(vector.reshape([2] * N), keep + rest).reshape(
        2 ** len(keep), -1)
    return matrix @ matrix.conj().T


def root_fidelity(rho, sigma):
    values, vectors = np.linalg.eigh(rho)
    sqrt_rho = (vectors * np.sqrt(np.clip(values, 0, None))) @ vectors.conj().T
    middle = sqrt_rho @ sigma @ sqrt_rho
    return float(np.sqrt(np.clip(np.linalg.eigvalsh(middle), 0, None)).sum())


def graph_metrics(graph, interaction=True):
    h = graph_hamiltonian(graph, interaction)
    energies, vectors = np.linalg.eigh(h)
    rows = []
    for node in range(N):
        branch0 = np.zeros(2 ** N, dtype=complex)
        branch0[0] = 1
        branch1 = np.zeros(2 ** N, dtype=complex)
        branch1[0] = math.cos(THETA / 2)
        branch1[1 << (N - 1 - node)] = math.sin(THETA / 2)
        coeff0 = vectors.conj().T @ branch0
        coeff1 = vectors.conj().T @ branch1
        visibilities, bounds = [], []
        inaccessible = [q for q in range(N) if q != node]
        for t in TIMES:
            f0 = vectors @ (np.exp(-1j * energies * t) * coeff0)
            f1 = vectors @ (np.exp(-1j * energies * t) * coeff1)
            recovered = apply_one_qubit(f1, node, ry(-THETA))
            visibilities.append(abs(np.vdot(f0, recovered)))
            rho0 = partial_trace_pure(f0, inaccessible)
            rho1 = partial_trace_pure(f1, inaccessible)
            bounds.append(root_fidelity(rho0, rho1))
        rows.append((np.asarray(visibilities), np.asarray(bounds)))
    return rows


def make_ensemble():
    base = nx.havel_hakimi_graph([3, 3, 2, 2, 2, 2])
    graphs, seen = [], set()
    for seed in range(2000):
        graph = base.copy()
        nx.double_edge_swap(graph, nswap=20, max_tries=500, seed=seed)
        if not nx.is_connected(graph):
            continue
        key = tuple(sorted(tuple(sorted(edge)) for edge in graph.edges()))
        if key not in seen:
            seen.add(key)
            graphs.append(graph)
        if len(graphs) == 24:
            break
    if len(graphs) != 24:
        raise RuntimeError("Could not generate 24 unique connected rewires")
    return graphs


def summarize(graph, interaction=True):
    rows = graph_metrics(graph, interaction)
    means = np.array([v.mean() for v, _ in rows])
    minima = np.array([v.min() for v, _ in rows])
    bound_means = np.array([b.mean() for _, b in rows])
    return {
        "mean": float(means.mean()),
        "placement_sd": float(means.std(ddof=1)),
        "mean_time_min": float(minima.mean()),
        "mean_bound": float(bound_means.mean()),
        "rows": rows,
    }


def main():
    graphs = make_ensemble()
    summaries = []
    for index, graph in enumerate(graphs):
        degree_sequence = sorted(dict(graph.degree()).values())
        assert degree_sequence == [2, 2, 2, 2, 3, 3]
        assert graph.number_of_edges() == 7
        result = summarize(graph, interaction=True)
        assert result["mean"] <= result["mean_bound"] + 1e-9
        assert all(abs(v[0] - 1.0) < 1e-10 for v, _ in result["rows"])
        result["graph"] = graph
        result["index"] = index
        result["clustering"] = nx.average_clustering(graph)
        result["lambda2"] = sorted(nx.laplacian_spectrum(graph))[1]
        summaries.append(result)

    control = summarize(graphs[0], interaction=False)
    assert abs(control["mean"] - 1.0) < 1e-10
    assert abs(control["mean_time_min"] - 1.0) < 1e-10

    means = np.array([r["mean"] for r in summaries])
    mins = np.array([r["mean_time_min"] for r in summaries])
    bounds = np.array([r["mean_bound"] for r in summaries])
    placements = np.array([r["placement_sd"] for r in summaries])
    clustering = np.array([r["clustering"] for r in summaries])
    lambda2 = np.array([r["lambda2"] for r in summaries])

    print("graphs=24 nodes=6 degree_sequence=[2,2,2,2,3,3] edges=7")
    print(f"coupling_per_edge={1/7:.9f} total_coupling=1.0")
    print(f"mean_visibility={means.mean():.9f}")
    print(f"sd_graph_means={means.std(ddof=1):.9f}")
    print(f"min_graph_mean={means.min():.9f} max_graph_mean={means.max():.9f}")
    print(f"mean_time_minimum={mins.mean():.9f}")
    print(f"mean_placement_sd={placements.mean():.9f}")
    print(f"mean_optimal_bound={bounds.mean():.9f}")
    print(f"corr_clustering_vs_mean={np.corrcoef(clustering, means)[0,1]:.9f}")
    print(f"corr_lambda2_vs_mean={np.corrcoef(lambda2, means)[0,1]:.9f}")
    print(f"no_interaction_control_mean={control['mean']:.9f}")
    print(f"no_interaction_control_min={control['mean_time_min']:.9f}")
    print("graph_index,clustering,lambda2,mean_visibility,mean_time_min")
    for r in summaries:
        print(f"{r['index']},{r['clustering']:.9f},{r['lambda2']:.9f},"
              f"{r['mean']:.9f},{r['mean_time_min']:.9f}")

    print("PASS: all 24 graphs share the same degree sequence and edge count.")
    print("PASS: total coupling is normalized identically.")
    print("PASS: all six record placements recover at t=0.")
    print("PASS: fixed local recovery stays below the inaccessible-state fidelity bound.")
    print("PASS: no-interaction negative control gives perfect recovery.")


if __name__ == "__main__":
    main()
