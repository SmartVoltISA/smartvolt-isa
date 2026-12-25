#!/usr/bin/env python3
"""Ω-PHYSICS v22: temperature, state-space diversity and dynamical activity.

Exact 2^6-state continuous-time Glauber Markov model.
Two connected graph topologies; total ferromagnetic coupling fixed to 1.
Test A: equilibrium temperature sweep.
Test B: vary initial distribution entropy at fixed bath temperature.
Requires numpy, scipy, pandas, networkx.
"""
from itertools import product
import numpy as np
import pandas as pd
import networkx as nx
from scipy.linalg import eigvals

N = 6
STATES = np.array(list(product([-1, 1], repeat=N)), dtype=int)
INDEX = {tuple(s): i for i, s in enumerate(STATES)}
TEMPS = [0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.60, 0.80, 1.0, 1.5, 2.0, 3.0, 5.0]
ALPHAS = [0, 0.25, 0.5, 1, 2, 4, 8, 16]

def graphs():
    return {
        "ring": nx.cycle_graph(N),
        "3_regular": nx.random_regular_graph(3, N, seed=20261225),
    }

def energy(graph):
    edges = list(graph.edges())
    coupling = 1.0 / len(edges)
    return -coupling * np.array([
        sum(s[i] * s[j] for i, j in edges) for s in STATES
    ], dtype=float)

def generator(graph, temperature):
    e = energy(graph)
    q = np.zeros((2**N, 2**N), dtype=float)
    for a, state in enumerate(STATES):
        for site in range(N):
            changed = state.copy()
            changed[site] *= -1
            b = INDEX[tuple(changed)]
            delta_e = e[b] - e[a]
            rate = 1.0 / (1.0 + np.exp(np.clip(delta_e / temperature, -700, 700)))
            q[a, b] = rate
        q[a, a] = -q[a].sum()
    return e, q

def shannon(p):
    p = p[p > 0]
    return float(-np.sum(p * np.log(p)))

def initial_distribution(e, alpha):
    logits = -alpha * (e - e.min())
    p = np.exp(logits - logits.max())
    return p / p.sum()

def equilibrium_distribution(e, temperature):
    logits = -(e - e.min()) / temperature
    p = np.exp(logits - logits.max())
    return p / p.sum()

def measure(graph, temperature, alpha):
    e, q = generator(graph, temperature)
    p = initial_distribution(e, alpha)
    peq = equilibrium_distribution(e, temperature)
    offdiag = q.copy()
    np.fill_diagonal(offdiag, 0.0)
    activity = float(np.sum(p[:, None] * offdiag))
    dp = p @ q
    dSdt = float(-np.sum(dp[p > 0] * (np.log(p[p > 0]) + 1.0)))
    kl = float(np.sum(p[p > 0] * np.log(p[p > 0] / peq[p > 0])))
    dKLdt = float(np.sum(dp[p > 0] * np.log(p[p > 0] / peq[p > 0])))
    ev = eigvals(q)
    negative = np.real(ev)[np.real(ev) < -1e-9]
    gap = float(-np.max(negative))
    return {
        "S": shannon(p), "D_eff": float(np.exp(shannon(p))),
        "activity_flips_per_time": activity, "dSdt_initial": dSdt,
        "KL_to_equilibrium": kl, "dKLdt_initial": dKLdt,
        "relaxation_gap": gap,
    }

def main():
    eq_rows, fixed_rows = [], []
    for graph_name, graph in graphs().items():
        e = energy(graph)
        for temp in TEMPS:
            # alpha = inverse bath temperature: equilibrium initial condition
            m = measure(graph, temp, 1.0 / temp)
            eq_rows.append({"graph": graph_name, "T": temp, **m})
        for temp in [0.20, 0.30, 0.60, 1.0]:
            for alpha in ALPHAS:
                m = measure(graph, temp, alpha)
                fixed_rows.append({"graph": graph_name, "T_bath": temp,
                                   "alpha_initial": alpha, **m})
    eq = pd.DataFrame(eq_rows)
    fixed = pd.DataFrame(fixed_rows)
    eq.to_csv("omega_v22_equilibrium_temperature.csv", index=False)
    fixed.to_csv("omega_v22_fixed_bath_vary_initial_information.csv", index=False)
    print("EQUILIBRIUM MEANS")
    print(eq.groupby("T").mean(numeric_only=True)[
        ["S", "D_eff", "activity_flips_per_time", "relaxation_gap"]
    ].round(6).to_string())
    print("FIXED-BATH ENTROPY/ACTIVITY CORRELATIONS")
    for temp, part in fixed.groupby("T_bath"):
        print(temp, part.S.corr(part.activity_flips_per_time))
    print("FIXED-BATH MEANS BY INITIAL ALPHA")
    print(fixed.groupby(["T_bath", "alpha_initial"]).mean(numeric_only=True)[
        ["S", "activity_flips_per_time", "dSdt_initial", "KL_to_equilibrium"]
    ].round(6).to_string())
    print("NOTE: activity is transition count per unit time, not spatial velocity.")

if __name__ == "__main__":
    main()
