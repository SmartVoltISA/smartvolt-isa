# Ω-PHYSICS v20 — Thermodynamic Corridor

## Status
Exact equilibrium calculation executed in Python on 4 connected, non-isomorphic six-node graphs with identical degree sequence. Script and report created in GitHub and read back for verification.

## Question
Does an intermediate temperature corridor appear where the system has both appreciable state diversity and appreciable structural correlations?

## Model and controls
- Six classical Ising spins, 64 microstates enumerated exactly.
- Four connected non-isomorphic graph classes, each with degree sequence [2,2,2,2,3,3].
- Ferromagnetic Ising energy: E(s) = -sum_(ij) J s_i s_j.
- Total coupling sum J fixed to 1 for every graph; each edge has J = 1 / number_of_edges.
- Exact Gibbs distribution p(s) = exp[-E(s)/T]/Z; dimensionless k_B = 1.
- Temperature grid: 80 points from 0.05 to 4.0.
- No Monte Carlo sampling error; finite-size and model limitations remain.

## Metrics
- S: Shannon/Gibbs entropy in nats.
- D_eff = exp(S): effective number of occupied microstates.
- S_norm = S / ln(64): normalized thermal diversity.
- M_abs: expected absolute magnetization, a global ordering measure.
- C_edge: mean spin correlation over graph edges.
- C_v: heat capacity from energy variance.
- Corridor score = S_norm × C_edge. This is an explicit operational definition of coexistence between diversity and edge organization, not a universal law.

## Results (averaged over graph classes)

| T | S_norm | D_eff | M_abs | C_edge | C_v | Corridor score |
|---:|---:|---:|---:|---:|---:|---:|
| 0.05 | 0.168 | 2.013 | 0.999 | 1.000 | 0.035 | 0.168 |
| 0.10 | 0.214 | 2.445 | 0.977 | 0.984 | 0.833 | 0.210 |
| 0.15 | 0.366 | 4.597 | 0.901 | 0.904 | 2.313 | 0.331 |
| 0.20 | 0.547 | 9.751 | 0.794 | 0.772 | 2.754 | 0.422 |
| 0.25 | 0.687 | 17.389 | 0.696 | 0.642 | 2.357 | 0.441 |
| 0.30 | 0.778 | 25.471 | 0.621 | 0.538 | 1.820 | 0.419 |
| 0.50 | 0.923 | 46.416 | 0.475 | 0.313 | 0.674 | 0.288 |
| 1.00 | 0.982 | 59.318 | 0.384 | 0.150 | 0.157 | 0.147 |
| 2.00 | 0.996 | 62.832 | 0.346 | 0.073 | 0.037 | 0.073 |
| 4.00 | 0.999 | 63.711 | 0.329 | 0.036 | 0.009 | 0.036 |

The 90%-of-maximum corridor score spans T = 0.20 to 0.30 on the sampled grid. The score maximum is at T = 0.25. Heat capacity peaks at T = 0.20 on this grid.

## Interpretation
This finite model exhibits the proposed corridor: at very low T the system is highly ordered but explores few microstates; at high T it explores many microstates but edge correlations weaken. An intermediate region has both substantial normalized entropy and substantial edge correlation.

The corridor is operationally defined by the product S_norm × C_edge and a 90%-of-maximum threshold. It is not a universal physical constant, and its location depends on coupling normalization, graph, size, and chosen metrics.

## Critical limitations
1. This is a classical equilibrium Ising model, not a quantum spin simulation.
2. It does not simulate an explicit heat reservoir, time evolution, dissipation, or entropy production.
3. Six spins are a very small finite system; no sharp thermodynamic phase transition is claimed.
4. Averaging four graph classes with the same degree sequence does not establish topology-independent behavior.
5. The residual magnetization at high temperature is finite-size behavior; it should not be interpreted as macroscopic spontaneous order.

## Next experiment
Scale system size and graph ensembles; compare fixed-total-coupling and fixed-per-edge-coupling conventions; test alternate interaction signs and disorder; then add Glauber/Lindblad thermal dynamics with a defined bath and measure relaxation, entropy production, and recovery separately.

## Reproducibility
Script: experiments/omega_physics_thermodynamic_corridor_v20.py
