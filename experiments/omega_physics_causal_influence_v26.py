"""Ω-PHYSICS v26: causal influence propagation on finite Glauber graphs.

Requires numpy, scipy, pandas. Exact 64-state continuous-time Markov evolution.
The intervention pair has identical distributions over the five untouched spins;
only spin 0 is clamped to +1 or -1 at t=0.
"""
import itertools
import numpy as np
import pandas as pd
from scipy.sparse.linalg import expm_multiply

N = 6
STATES = np.array(list(itertools.product([-1, 1], repeat=N)), dtype=int)
TIMES = np.linspace(0.0, 8.0, 81)
TEMPERATURES = (0.2, 0.3, 0.6, 1.0)

def edges_for(name):
    if name == "ring":
        return [(i, (i + 1) % N) for i in range(N)]
    if name == "prism3regular":
        return [(0,1),(1,2),(2,0),(3,4),(4,5),(5,3),(0,3),(1,4),(2,5)]
    raise ValueError(name)

def energy_table(edges):
    coupling = 1.0 / len(edges)  # total edge coupling is 1
    return np.array([-coupling * sum(s[i]*s[j] for i,j in edges)
                     for s in STATES])

def generator(energies, temperature):
    # Column-vector convention: dp/dt = Q @ p.
    q = np.zeros((len(STATES), len(STATES)))
    lookup = {tuple(s): i for i,s in enumerate(STATES)}
    for a, state in enumerate(STATES):
        for node in range(N):
            flipped = state.copy()
            flipped[node] *= -1
            b = lookup[tuple(flipped)]
            delta_e = energies[b] - energies[a]
            rate = 1.0 / (1.0 + np.exp(np.clip(delta_e/temperature, -700, 700)))
            q[b, a] += rate
            q[a, a] -= rate
    return q

def intervention_pair(energies, temperature):
    weights = np.exp(-(energies - energies.min()) / temperature)
    equilibrium = weights / weights.sum()
    plus = np.zeros(len(STATES))
    minus = np.zeros(len(STATES))
    # Preserve the same Gibbs-marginal distribution over nodes 1..5.
    rest_marginal = {}
    for i, state in enumerate(STATES):
        key = tuple(state[1:])
        rest_marginal[key] = rest_marginal.get(key, 0.0) + equilibrium[i]
    for i, state in enumerate(STATES):
        mass = rest_marginal[tuple(state[1:])]
        if state[0] == 1:
            plus[i] = mass
        else:
            minus[i] = mass
    assert np.isclose(plus.sum(), 1.0) and np.isclose(minus.sum(), 1.0)
    return plus, minus

def graph_distances(edges):
    d = np.full((N,N), 99, dtype=int)
    np.fill_diagonal(d, 0)
    for i,j in edges:
        d[i,j] = d[j,i] = 1
    for k in range(N):
        d = np.minimum(d, d[:,k,None] + d[None,k,:])
    return d

def run():
    rows = []
    for graph in ("ring", "prism3regular"):
        edges = edges_for(graph)
        distances = graph_distances(edges)
        energies = energy_table(edges)
        for temperature in TEMPERATURES:
            q = generator(energies, temperature)
            p_plus, p_minus = intervention_pair(energies, temperature)
            plus_series = np.array([expm_multiply(q*t, p_plus) for t in TIMES])
            minus_series = np.array([expm_multiply(q*t, p_minus) for t in TIMES])
            for node in range(N):
                influence = []
                mask_minus = STATES[:,node] == -1
                mask_plus = STATES[:,node] == 1
                for pa, pb in zip(plus_series, minus_series):
                    ma = np.array([pa[mask_minus].sum(), pa[mask_plus].sum()])
                    mb = np.array([pb[mask_minus].sum(), pb[mask_plus].sum()])
                    influence.append(0.5 * np.abs(ma-mb).sum())
                influence = np.asarray(influence)
                peak = int(np.argmax(influence))
                rows.append({
                    "graph": graph, "T": temperature, "node": node,
                    "distance": int(distances[0,node]),
                    "initial_influence": influence[0],
                    "peak_influence": influence[peak],
                    "peak_time": TIMES[peak],
                    "influence_t2": influence[np.argmin(np.abs(TIMES-2.0))],
                    "influence_t8": influence[-1],
                    "auc": np.trapezoid(influence, TIMES),
                })
    result = pd.DataFrame(rows)
    result.to_csv("omega_v26_causal_influence.csv", index=False, float_format="%.9f")
    print(result.groupby(["graph","T","distance"])[
        ["peak_influence","auc","influence_t2","influence_t8"]].mean().to_string())
    return result

if __name__ == "__main__":
    run()
