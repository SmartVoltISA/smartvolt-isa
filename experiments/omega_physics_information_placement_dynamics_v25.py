#!/usr/bin/env python3
"""Ω-PHYSICS v25: time evolution of matched-energy/entropy information placement.

Exact six-spin continuous-time Glauber Markov dynamics. Initial aligned and
anti-aligned distributions have identical probability mass in each energy
shell and identical within-shell probability multisets. Therefore their
normalization, mean energy and Shannon entropy match exactly.
Requires numpy, pandas, networkx, scipy.
"""
from itertools import product
import numpy as np
import pandas as pd
import networkx as nx
from scipy.sparse.linalg import expm_multiply

N, T_BATH = 6, 0.30
TIMES = np.linspace(0.0, 5.0, 51)
STATES = np.array(list(product([-1, 1], repeat=N)), dtype=int)
INDEX = {tuple(s): i for i, s in enumerate(STATES)}

def build_model(graph):
    edges = list(graph.edges())
    coupling = 1.0 / len(edges)
    energies = -coupling * np.array([
        sum(s[i] * s[j] for i, j in edges) for s in STATES
    ], dtype=float)
    q = np.zeros((2**N, 2**N), dtype=float)
    activity = np.zeros(2**N, dtype=float)
    for a, state in enumerate(STATES):
        for site in range(N):
            changed = state.copy()
            changed[site] *= -1
            b = INDEX[tuple(changed)]
            delta_e = energies[b] - energies[a]
            rate = 1.0 / (1.0 + np.exp(np.clip(delta_e / T_BATH, -700, 700)))
            q[a, b] = rate
            activity[a] += rate
        q[a, a] = -activity[a]
    return energies, q, activity

def shannon(p):
    p = p[p > 1e-15]
    return float(-np.sum(p * np.log(p)))

def initial_pair(energies, activity, eta=2.0):
    logits = -(energies - energies.min()) / T_BATH
    gibbs = np.exp(logits - logits.max())
    gibbs /= gibbs.sum()
    aligned = np.zeros_like(gibbs)
    anti = np.zeros_like(gibbs)
    for shell in np.unique(np.round(energies, 12)):
        ix = np.where(np.isclose(energies, shell, atol=1e-10))[0]
        mass = gibbs[ix].sum()
        local = activity[ix]
        scale = local.std()
        z = eta * (local - local.mean()) / (scale if scale > 1e-12 else 1.0)
        weights = np.exp(z - z.max())
        weights = mass * weights / weights.sum()
        same_multiset = np.sort(weights)
        ascending = np.argsort(local, kind="stable")
        descending = np.argsort(-local, kind="stable")
        aligned[ix[ascending]] = same_multiset
        anti[ix[descending]] = same_multiset
    assert abs(aligned.sum() - anti.sum()) < 1e-12
    assert abs(aligned @ energies - anti @ energies) < 1e-12
    assert abs(shannon(aligned) - shannon(anti)) < 1e-10
    return aligned, anti

def pair_mutual_information(p, i, j):
    joint = np.zeros((2, 2), dtype=float)
    for k, state in enumerate(STATES):
        joint[(state[i] + 1)//2, (state[j] + 1)//2] += p[k]
    pi, pj = joint.sum(axis=1), joint.sum(axis=0)
    value = 0.0
    for a in range(2):
        for b in range(2):
            if joint[a, b] > 0:
                value += joint[a, b] * np.log(joint[a, b] / (pi[a] * pj[b]))
    return float(value)

def measure(p, q, activity, graph):
    entropy = shannon(p)
    distances = dict(nx.all_pairs_shortest_path_length(graph))
    by_distance = {}
    for i in range(N):
        for j in range(i + 1, N):
            d = distances[i][j]
            by_distance.setdefault(d, []).append(pair_mutual_information(p, i, j))
    return {
        "entropy_nats": entropy,
        "effective_states": float(np.exp(entropy)),
        "activity_flips_per_time": float(p @ activity),
        "mean_pair_MI_distance_1": float(np.mean(by_distance.get(1, [np.nan]))),
        "mean_pair_MI_distance_2": float(np.mean(by_distance.get(2, [np.nan]))),
        "mean_pair_MI_distance_3": float(np.mean(by_distance.get(3, [np.nan]))),
    }

def main():
    graphs = {
        "ring": nx.cycle_graph(N),
        "3_regular": nx.random_regular_graph(3, N, seed=20261225),
    }
    rows = []
    for name, graph in graphs.items():
        energies, q, activity = build_model(graph)
        aligned, anti = initial_pair(energies, activity)
        for label, initial in [("aligned", aligned), ("anti_aligned", anti)]:
            for t in TIMES:
                p = expm_multiply(q.T * t, initial)
                rows.append({"graph": name, "placement": label, "time": t,
                             **measure(p, q, activity, graph)})
    df = pd.DataFrame(rows)
    df.to_csv("omega_v25_information_placement_dynamics.csv", index=False)
    print(df[(df.time.isin([0, 0.5, 1, 2, 5]))].to_string(index=False))
    print("Initial matched-pair invariants verified: normalization, mean energy, entropy.")
    print("Activity is transition count per model time; pair MI is not signal velocity.")

if __name__ == "__main__":
    main()
