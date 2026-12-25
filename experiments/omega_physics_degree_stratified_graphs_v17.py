#!/usr/bin/env python3
"""Omega Physics v17: degree-sequence-stratified graph classes.

Six environment qubits. Uses NetworkX graph atlas to enumerate distinct
connected unlabeled graph classes with three preregistered degree sequences.
All edges in each graph share weights summing to one. The record is written
into every node in turn; only that node is accessible for inverse recovery.

Primary outcomes:
  1. time-and-placement mean visibility
  2. mean of placement-specific time minima

Negative control: same record/recovery operations with H_E = 0.
"""
from __future__ import annotations
import math
import numpy as np
import networkx as nx

N = 6
THETA = math.pi / 2
TIMES = np.linspace(0.0, 2 * math.pi, 21)
DEGREE_SEQUENCES = {
    (3, 3, 2, 2, 1, 1),
    (3, 3, 2, 2, 2, 2),
    (4, 4, 3, 3, 2, 2),
}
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
    tensor = np.moveaxis(vector.reshape([2] * N), node, 0)
    tensor = (gate @ tensor.reshape(2, -1)).reshape([2] + [2] * (N - 1))
    return np.moveaxis(tensor, 0, node).reshape(-1)


def graph_metrics(graph, interaction=True):
    h = graph_hamiltonian(graph, interaction)
    energies, vectors = np.linalg.eigh(h)
    node_means, node_minima = [], []
    for node in range(N):
        branch0 = np.zeros(2 ** N, dtype=complex)
        branch0[0] = 1.0
        branch1 = np.zeros(2 ** N, dtype=complex)
        branch1[0] = math.cos(THETA / 2)
        branch1[1 << (N - 1 - node)] = math.sin(THETA / 2)
        coeff0 = vectors.conj().T @ branch0
        coeff1 = vectors.conj().T @ branch1
        visibility = []
        for time in TIMES:
            phase = np.exp(-1j * energies * time)
            f0 = vectors @ (phase * coeff0)
            f1 = vectors @ (phase * coeff1)
            recovered = apply_one_qubit(f1, node, ry(-THETA))
            visibility.append(abs(np.vdot(f0, recovered)))
        visibility = np.asarray(visibility)
        node_means.append(float(visibility.mean()))
        node_minima.append(float(visibility.min()))
    return {
        "mean_visibility": float(np.mean(node_means)),
        "mean_time_minimum": float(np.mean(node_minima)),
        "placement_sd": float(np.std(node_means, ddof=1)),
    }


def enumerate_graph_classes():
    grouped = {}
    for graph in nx.graph_atlas_g():
        if graph.number_of_nodes() != N or not nx.is_connected(graph):
            continue
        degree_sequence = tuple(sorted(dict(graph.degree()).values(), reverse=True))
        if degree_sequence not in DEGREE_SEQUENCES:
            continue
        grouped.setdefault(degree_sequence, []).append(
            nx.convert_node_labels_to_integers(graph))
    return grouped


def main():
    grouped = enumerate_graph_classes()
    records = []
    for degree_sequence in sorted(DEGREE_SEQUENCES, reverse=True):
        graphs = grouped.get(degree_sequence, [])
        if not graphs:
            raise RuntimeError(f"No graph classes for {degree_sequence}")
        for graph in graphs:
            result = graph_metrics(graph, interaction=True)
            control = graph_metrics(graph, interaction=False)
            assert abs(control["mean_visibility"] - 1.0) < 1e-10
            assert abs(control["mean_time_minimum"] - 1.0) < 1e-10
            assert result["mean_visibility"] <= 1.0 + 1e-10
            records.append({
                "degree_sequence": degree_sequence,
                "edges": graph.number_of_edges(),
                "graph6": nx.to_graph6_bytes(graph, header=False).decode().strip(),
                "clustering": nx.average_clustering(graph),
                "lambda2": float(sorted(nx.laplacian_spectrum(graph))[1]),
                **result,
            })

    print("degree_sequence,edges,graph6,clustering,lambda2,mean_visibility,"
          "mean_time_minimum,placement_sd")
    for r in records:
        print(f"{'-'.join(map(str,r['degree_sequence']))},{r['edges']},"
              f"{r['graph6']},{r['clustering']:.9f},{r['lambda2']:.9f},"
              f"{r['mean_visibility']:.9f},{r['mean_time_minimum']:.9f},"
              f"{r['placement_sd']:.9f}")

    means = np.array([r["mean_visibility"] for r in records])
    minima = np.array([r["mean_time_minimum"] for r in records])
    placements = np.array([r["placement_sd"] for r in records])
    clustering = np.array([r["clustering"] for r in records])
    lambda2 = np.array([r["lambda2"] for r in records])
    print(f"graph_classes={len(records)}")
    print(f"overall_mean={means.mean():.9f}")
    print(f"sd_between_classes={means.std(ddof=1):.9f}")
    print(f"min_class_mean={means.min():.9f} max_class_mean={means.max():.9f}")
    print(f"mean_time_minimum={minima.mean():.9f}")
    print(f"mean_placement_sd={placements.mean():.9f}")
    print(f"corr_clustering={np.corrcoef(clustering,means)[0,1]:.9f}")
    print(f"corr_lambda2={np.corrcoef(lambda2,means)[0,1]:.9f}")
    print("PASS: graph classes are non-isomorphic atlas representatives.")
    print("PASS: degree sequences are stratified and edge weights sum to one.")
    print("PASS: no-interaction negative control returns visibility 1.")
    print("PASS: primary metrics are computed across every node and time sample.")


if __name__ == "__main__":
    main()
