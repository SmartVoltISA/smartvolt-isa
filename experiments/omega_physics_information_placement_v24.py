#!/usr/bin/env python3
"""Ω-PHYSICS v24: same energy and entropy, different information placement.

Six-spin exact continuous-time Glauber model. Within each energy shell,
construct the same multiset of probabilities, then assign high probabilities
to high-activity or low-activity microstates. This preserves shell mass,
mean energy, and Shannon entropy while changing placement relative to the
transition network.
Requires numpy, pandas, networkx.
"""
from itertools import product
import numpy as np
import pandas as pd
import networkx as nx

N = 6
T_BATH = 0.30
ETAS = [0.5, 1.0, 2.0, 4.0]
STATES = np.array(list(product([-1, 1], repeat=N)), dtype=int)
STATE_INDEX = {tuple(s): i for i, s in enumerate(STATES)}

def build_model(graph):
    edges = list(graph.edges())
    J = 1.0 / len(edges)
    energy = -J * np.array([
        sum(s[i] * s[j] for i, j in edges) for s in STATES
    ], dtype=float)
    q = np.zeros((2**N, 2**N), dtype=float)
    for a, state in enumerate(STATES):
        for site in range(N):
            flipped = state.copy()
            flipped[site] *= -1
            b = STATE_INDEX[tuple(flipped)]
            delta_e = energy[b] - energy[a]
            q[a, b] = 1.0 / (1.0 + np.exp(np.clip(delta_e / T_BATH, -700, 700)))
    return energy, q, q.sum(axis=1)

def entropy(p):
    nz = p > 0
    return float(-np.sum(p[nz] * np.log(p[nz])))

def construct_pair(energy, activity, eta):
    # Gibbs shell masses fix the probability mass at every energy.
    logits = -(energy - energy.min()) / T_BATH
    gibbs = np.exp(logits - logits.max())
    gibbs /= gibbs.sum()
    aligned = np.zeros_like(gibbs)
    anti = np.zeros_like(gibbs)
    for shell_energy in np.unique(np.round(energy, 12)):
        idx = np.where(np.isclose(energy, shell_energy, atol=1e-10))[0]
        shell_mass = gibbs[idx].sum()
        local_activity = activity[idx]
        scale = local_activity.std()
        z = eta * (local_activity - local_activity.mean()) / (scale if scale > 1e-12 else 1.0)
        weights = np.exp(z - z.max())
        weights = shell_mass * weights / weights.sum()
        sorted_weights = np.sort(weights)
        # Same probability multiset, opposite assignment to local activity.
        ascending = np.argsort(local_activity, kind="stable")
        descending = np.argsort(-local_activity, kind="stable")
        aligned[idx[ascending]] = sorted_weights
        anti[idx[descending]] = sorted_weights
    return gibbs, aligned, anti

def summarize(name, distribution, p, energy, activity):
    return {
        "graph": name,
        "distribution": distribution,
        "mean_energy": float(p @ energy),
        "entropy_nats": entropy(p),
        "effective_states": float(np.exp(entropy(p))),
        "activity_flips_per_time": float(p @ activity),
        "probability_mass_error": float(abs(p.sum() - 1.0)),
    }

def main():
    graph_set = {
        "ring": nx.cycle_graph(N),
        "3_regular": nx.random_regular_graph(3, N, seed=20261225),
    }
    rows = []
    for graph_name, graph in graph_set.items():
        energy, q, activity = build_model(graph)
        for eta in ETAS:
            gibbs, aligned, anti = construct_pair(energy, activity, eta)
            rows.extend([
                summarize(graph_name, f"gibbs_reference_eta_{eta}", gibbs, energy, activity),
                summarize(graph_name, f"aligned_eta_{eta}", aligned, energy, activity),
                summarize(graph_name, f"anti_aligned_eta_{eta}", anti, energy, activity),
            ])
            # Explicit invariants for the matched pair.
            assert abs(aligned.sum() - anti.sum()) < 1e-12
            assert abs(aligned @ energy - anti @ energy) < 1e-12
            assert abs(entropy(aligned) - entropy(anti)) < 1e-10
    df = pd.DataFrame(rows)
    df.to_csv("omega_v24_same_energy_entropy_placement.csv", index=False)
    print(df.to_string(index=False, float_format=lambda x: f"{x:.9f}"))
    print("PASS: aligned/anti-aligned pairs match normalization, mean energy and entropy.")
    print("Interpretation: activity depends on probability placement relative to transition rates, not entropy alone.")

if __name__ == "__main__":
    main()
