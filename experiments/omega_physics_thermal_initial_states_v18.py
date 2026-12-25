#!/usr/bin/env python3
"""Ω-PHYSICS v18: thermal initial states and branch distinguishability.

Closed-system screening experiment. This is NOT a thermal-bath simulation.
Units: k_B = 1; total Heisenberg edge coupling = 1 per graph.
Requires: numpy, scipy, networkx.
"""
import numpy as np
import networkx as nx
from scipy.linalg import eigh

N = 6
TEMPERATURES = [0.0, 0.1, 0.5, 2.0, 10.0]
TIMES = np.linspace(0.0, 2.0 * np.pi, 13)
ACCESSIBLE = [0, 1, 2]
G_RECORD = 1.0

I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.diag([1, -1]).astype(complex)

def one_site(op, site):
    mats = [I2] * N
    mats[site] = op
    out = mats[0]
    for mat in mats[1:]:
        out = np.kron(out, mat)
    return out

XS = [one_site(X, i) for i in range(N)]
YS = [one_site(Y, i) for i in range(N)]
ZS = [one_site(Z, i) for i in range(N)]

def graph_classes():
    found = []
    target = [2, 2, 2, 2, 3, 3]
    for graph in nx.graph_atlas_g():
        if (len(graph) == N and nx.is_connected(graph)
                and sorted(dict(graph.degree()).values()) == target):
            found.append(nx.convert_node_labels_to_integers(graph))
    return found

def environment_hamiltonian(graph):
    edges = list(graph.edges())
    h = np.zeros((2**N, 2**N), dtype=complex)
    for i, j in edges:
        h += (XS[i] @ XS[j] + YS[i] @ YS[j] + ZS[i] @ ZS[j]) / (4 * len(edges))
    return h

def thermal_state(h, temperature):
    values, vectors = eigh(h)
    if temperature == 0:
        ground = np.isclose(values, values.min(), atol=1e-9)
        basis = vectors[:, ground]
        return basis @ basis.conj().T / basis.shape[1]
    weights = np.exp(-(values - values.min()) / temperature)
    weights /= weights.sum()
    return (vectors * weights) @ vectors.conj().T

def evolve(h, rho, t):
    values, vectors = eigh(h)
    phases = np.exp(-1j * values * t)
    unitary = (vectors * phases) @ vectors.conj().T
    return unitary @ rho @ unitary.conj().T

def partial_trace(rho, keep):
    traced = [i for i in range(N) if i not in keep]
    order = list(keep) + traced
    tensor = rho.reshape([2] * (2 * N)).transpose(order + [i + N for i in order])
    dk, dt = 2**len(keep), 2**len(traced)
    tensor = tensor.reshape(dk, dt, dk, dt)
    return np.einsum("aibi->ab", tensor)

def root_fidelity(rho, sigma):
    values, vectors = eigh((rho + rho.conj().T) / 2)
    sqrt_rho = (vectors * np.sqrt(np.clip(values, 0, None))) @ vectors.conj().T
    middle = sqrt_rho @ sigma @ sqrt_rho
    eigenvalues = np.linalg.eigvalsh((middle + middle.conj().T) / 2)
    return float(np.sqrt(np.clip(eigenvalues, 0, None)).sum().real)

def von_neumann_entropy(rho):
    values = np.linalg.eigvalsh((rho + rho.conj().T) / 2)
    values = values[values > 1e-14]
    return float(-np.sum(values * np.log(values)))

def main():
    graphs = graph_classes()
    print(f"graph_classes={len(graphs)}")
    rows = []
    for graph_id, graph in enumerate(graphs):
        h = environment_hamiltonian(graph)
        h_plus = h + 0.5 * G_RECORD * ZS[0]
        h_minus = h - 0.5 * G_RECORD * ZS[0]
        for temperature in TEMPERATURES:
            rho = thermal_state(h, temperature)
            energy = float(np.trace(rho @ h).real)
            entropy = von_neumann_entropy(rho)
            for t in TIMES:
                plus = evolve(h_plus, rho, t)
                minus = evolve(h_minus, rho, t)
                global_f = root_fidelity(plus, minus)
                local_plus = partial_trace(plus, ACCESSIBLE)
                local_minus = partial_trace(minus, ACCESSIBLE)
                local_f = root_fidelity(local_plus, local_minus)
                rows.append((graph_id, temperature, t, energy, entropy,
                             global_f, local_f))
    print("T,mean_E,mean_S,mean_global_root_fidelity,mean_local_root_fidelity")
    for temperature in TEMPERATURES:
        subset = [r for r in rows if r[1] == temperature]
        print(f"{temperature:g},{np.mean([r[3] for r in subset]):.6f},"
              f"{np.mean([r[4] for r in subset]):.6f},"
              f"{np.mean([r[5] for r in subset]):.6f},"
              f"{np.mean([r[6] for r in subset]):.6f}")
    # Negative control: no conditional coupling => branch states coincide.
    h = environment_hamiltonian(graphs[0])
    rho = thermal_state(h, 0.5)
    p = evolve(h, rho, TIMES[-1])
    m = evolve(h, rho, TIMES[-1])
    control = root_fidelity(p, m)
    print(f"negative_control_no_branch_coupling={control:.12f}")
    print("CAUTION: branch-state fidelity is distinguishability, not recovery fidelity.")

if __name__ == "__main__":
    main()
