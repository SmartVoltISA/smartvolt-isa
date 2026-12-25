#!/usr/bin/env python3
"""Ω-PHYSICS v21: finite-size thermal corridor screening.

Exact enumeration of ferromagnetic Ising microstates for N=6,8,10,12.
Three connected graph families per size; total edge coupling fixed to 1.
This is an equilibrium toy model, not a universal phase-transition claim.
Requires numpy, pandas, networkx.
"""
import itertools
import numpy as np
import pandas as pd
import networkx as nx

SIZES = [6, 8, 10, 12]
TEMPERATURES = np.round(np.arange(0.05, 0.401, 0.01), 2)
SEED = 20261225

def graph_families(n):
    ring = nx.cycle_graph(n)
    regular = nx.random_regular_graph(3, n, seed=SEED + n)
    hub = nx.star_graph(n - 1)
    for i in range(1, n - 1, 2):
        hub.add_edge(i, i + 1)
    return {"ring": ring, "3_regular": regular, "hub_links": hub}

def exact_curve(n, graph_name, graph):
    spins = np.array(list(itertools.product([-1.0, 1.0], repeat=n)))
    edges = list(graph.edges())
    products = np.stack([spins[:, i] * spins[:, j] for i, j in edges], axis=1)
    coupling = 1.0 / len(edges)
    energy = -coupling * products.sum(axis=1)
    rows = []
    for temp in TEMPERATURES:
        logits = -(energy - energy.min()) / temp
        weights = np.exp(logits - logits.max())
        p = weights / weights.sum()
        nz = p > 0
        entropy = float(-np.sum(p[nz] * np.log(p[nz])))
        mean_e = float(np.dot(p, energy))
        heat_capacity = float((np.dot(p, energy**2) - mean_e**2) / temp**2)
        edge_corr = float(np.sum(p[:, None] * products) / len(edges))
        normalized_entropy = entropy / (n * np.log(2))
        score = normalized_entropy * edge_corr
        rows.append((n, graph_name, temp, entropy, np.exp(entropy),
                     edge_corr, normalized_entropy, score, heat_capacity, mean_e))
    return rows

def main():
    rows = []
    for n in SIZES:
        for name, graph in graph_families(n).items():
            rows.extend(exact_curve(n, name, graph))
    df = pd.DataFrame(rows, columns=[
        "n", "graph", "T", "S", "D_eff", "edge_corr", "S_norm",
        "corridor_score", "Cv", "E"
    ])
    df.to_csv("omega_v21_all_curves.csv", index=False)
    mean = df.groupby(["n", "T"], as_index=False).mean(numeric_only=True)
    summaries = []
    for n, part in mean.groupby("n"):
        peak = part.loc[part["corridor_score"].idxmax()]
        band = part[part["corridor_score"] >= 0.9 * peak["corridor_score"]]
        cv_peak = part.loc[part["Cv"].idxmax()]
        summaries.append({
            "n": int(n), "peak_T": float(peak["T"]),
            "score_peak": float(peak["corridor_score"]),
            "corridor_low": float(band["T"].min()),
            "corridor_high": float(band["T"].max()),
            "Cv_peak_T": float(cv_peak["T"]),
            "D_eff_at_peak": float(peak["D_eff"]),
            "edge_corr_at_peak": float(peak["edge_corr"])
        })
    print(pd.DataFrame(summaries).to_string(index=False))
    print("Negative control: J_total=0 gives S=N*ln(2), D_eff=2**N, "
          "and zero interaction-defined edge organization.")

if __name__ == "__main__":
    main()
