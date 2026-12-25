#!/usr/bin/env python3
"""Ω-PHYSICS v20: exact thermal corridor in a finite Ising network.

Exact Gibbs equilibrium for six classical spins on connected graph classes
with identical degree sequence. This is an equilibrium statistical-mechanics
baseline, not yet a quantum open-system / reservoir simulation.
Requires: numpy, pandas, networkx.
"""
from itertools import product
import numpy as np
import pandas as pd
import networkx as nx

N = 6
TEMPERATURES = np.linspace(0.05, 4.0, 80)
TARGET_DEGREES = [2, 2, 2, 2, 3, 3]
TOTAL_COUPLING = 1.0
CORRIDOR_FRACTION_OF_MAX = 0.90
SPINS = np.asarray(list(product([-1.0, 1.0], repeat=N)))

def graph_classes():
    result = []
    for graph in nx.graph_atlas_g():
        if (len(graph) == N and nx.is_connected(graph)
                and sorted(dict(graph.degree()).values()) == TARGET_DEGREES):
            result.append(nx.convert_node_labels_to_integers(graph))
    return result

def evaluate_graph(graph, graph_id):
    edges = list(graph.edges())
    coupling = TOTAL_COUPLING / len(edges)
    edge_products = np.asarray(
        [SPINS[:, i] * SPINS[:, j] for i, j in edges]
    ).T
    energies = -coupling * edge_products.sum(axis=1)
    rows = []
    for temperature in TEMPERATURES:
        log_weights = -(energies - energies.min()) / temperature
        probabilities = np.exp(log_weights - log_weights.max())
        probabilities /= probabilities.sum()
        entropy = -np.sum(probabilities * np.log(probabilities))
        mean_energy = float(np.sum(probabilities * energies))
        mean_energy_sq = float(np.sum(probabilities * energies**2))
        heat_capacity = (mean_energy_sq - mean_energy**2) / temperature**2
        abs_magnetization = np.abs(SPINS.mean(axis=1))
        mean_abs_magnetization = float(probabilities @ abs_magnetization)
        mean_edge_correlation = float(
            np.mean(probabilities @ edge_products)
        )
        effective_states = float(np.exp(entropy))
        rows.append({
            "graph_id": graph_id,
            "temperature": float(temperature),
            "entropy_nats": float(entropy),
            "effective_states": effective_states,
            "normalized_entropy": float(entropy / np.log(2**N)),
            "mean_abs_magnetization": mean_abs_magnetization,
            "mean_edge_correlation": mean_edge_correlation,
            "mean_energy": mean_energy,
            "heat_capacity": float(heat_capacity),
        })
    return rows

def main():
    graphs = graph_classes()
    if len(graphs) != 4:
        raise RuntimeError(f"Expected 4 graph classes, got {len(graphs)}")
    data = []
    for graph_id, graph in enumerate(graphs):
        data.extend(evaluate_graph(graph, graph_id))
    frame = pd.DataFrame(data)
    mean = frame.groupby("temperature").mean(numeric_only=True)
    mean["corridor_score"] = (
        mean["normalized_entropy"] * mean["mean_edge_correlation"]
    )
    best_temperature = float(mean["corridor_score"].idxmax())
    best_score = float(mean["corridor_score"].max())
    corridor = mean[mean["corridor_score"] >=
                    CORRIDOR_FRACTION_OF_MAX * best_score]
    peak_cv_temperature = float(mean["heat_capacity"].idxmax())
    print(f"graph_classes={len(graphs)}")
    print(f"degree_sequence={TARGET_DEGREES}")
    print(f"temperature_grid_points={len(TEMPERATURES)}")
    print(f"best_corridor_temperature={best_temperature:.6f}")
    print(f"best_corridor_score={best_score:.6f}")
    print(f"90pct_corridor=[{corridor.index.min():.6f},"
          f"{corridor.index.max():.6f}]")
    print(f"heat_capacity_peak_temperature={peak_cv_temperature:.6f}")
    print("T,S_norm,Deff,Mabs,Cedge,Cv,corridor_score")
    for t in [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.50, 1.0, 2.0, 4.0]:
        idx = mean.index[np.argmin(np.abs(mean.index.to_numpy() - t))]
        r = mean.loc[idx]
        print(f"{idx:.4f},{r.normalized_entropy:.6f},"
              f"{r.effective_states:.6f},{r.mean_abs_magnetization:.6f},"
              f"{r.mean_edge_correlation:.6f},{r.heat_capacity:.6f},"
              f"{r.corridor_score:.6f}")
    print("NOTE: finite six-spin classical equilibrium model; no kinetic bath.")

if __name__ == "__main__":
    main()
