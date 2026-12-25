#!/usr/bin/env python3
"""Ω-PHYSICS v23: matched mean energy, different initial information entropy.

Exact six-spin continuous-time Glauber model. Linear programming constructs
minimum/maximum activity distributions under identical normalization and
mean-energy constraints. Gibbs distribution is the maximum-entropy member
for the same mean energy. Requires numpy, scipy, networkx, pandas.
"""
from itertools import product
import numpy as np
import networkx as nx
import pandas as pd
from scipy.optimize import linprog

N = 6
T_BATH = 0.30
STATES = np.array(list(product([-1, 1], repeat=N)), dtype=int)
INDEX = {tuple(s): i for i, s in enumerate(STATES)}

def model(graph):
    edges = list(graph.edges())
    coupling = 1.0 / len(edges)
    energies = -coupling * np.array([
        sum(s[i] * s[j] for i, j in edges) for s in STATES
    ], dtype=float)
    q = np.zeros((2**N, 2**N), dtype=float)
    for a, state in enumerate(STATES):
        for site in range(N):
            flipped = state.copy()
            flipped[site] *= -1
            b = INDEX[tuple(flipped)]
            delta_e = energies[b] - energies[a]
            q[a, b] = 1.0 / (1.0 + np.exp(np.clip(delta_e / T_BATH, -700, 700)))
    activity = q.sum(axis=1)
    return energies, q, activity

def entropy(p):
    p = p[p > 0]
    return float(-np.sum(p * np.log(p)))

def gibbs_at_bath_temperature(energies):
    logits = -(energies - energies.min()) / T_BATH
    p = np.exp(logits - logits.max())
    return p / p.sum()

def solve_graph(name, graph):
    energies, q, activity = model(graph)
    p_gibbs = gibbs_at_bath_temperature(energies)
    target_energy = float(p_gibbs @ energies)
    aeq = np.vstack([np.ones(len(energies)), energies])
    beq = np.array([1.0, target_energy])
    low = linprog(activity, A_eq=aeq, b_eq=beq,
                  bounds=(0, None), method="highs")
    high = linprog(-activity, A_eq=aeq, b_eq=beq,
                   bounds=(0, None), method="highs")
    if not low.success or not high.success:
        raise RuntimeError("Linear program failed")
    cases = [
        ("minimum_activity", low.x),
        ("maximum_activity", high.x),
        ("maximum_entropy_gibbs", p_gibbs),
    ]
    rows = []
    for label, p in cases:
        dp = p @ q
        h = entropy(p)
        dsdt = float(-np.sum(dp[p > 0] * (np.log(p[p > 0]) + 1.0)))
        rows.append({
            "graph": name, "distribution": label,
            "mean_energy": float(p @ energies),
            "entropy_nats": h, "effective_states": float(np.exp(h)),
            "activity_flips_per_time": float(p @ activity),
            "initial_dS_dt": dsdt,
            "support_size": int(np.count_nonzero(p > 1e-9)),
        })
    return rows

def main():
    graphs = {
        "ring": nx.cycle_graph(N),
        "3_regular": nx.random_regular_graph(3, N, seed=20261225),
    }
    rows = []
    for name, graph in graphs.items():
        rows.extend(solve_graph(name, graph))
    df = pd.DataFrame(rows)
    df.to_csv("omega_v23_matched_energy_distributions.csv", index=False)
    print(df.to_string(index=False, float_format=lambda x: f"{x:.9f}"))
    print("Constraint: within each graph, all distributions have the same mean energy.")
    print("Caution: entropy is not independently randomized; LP extremes and Gibbs states differ in microstate placement.")

if __name__ == "__main__":
    main()
