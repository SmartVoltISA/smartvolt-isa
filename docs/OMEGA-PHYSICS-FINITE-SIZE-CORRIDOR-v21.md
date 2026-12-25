# Ω-PHYSICS v21 — Finite-Size Thermal Corridor

## Question
Does the intermediate-temperature balance between configurational diversity and interaction order persist as system size changes?

## Model and fixed design
- Classical ferromagnetic Ising spins, exact enumeration of all 2^N configurations.
- N = 6, 8, 10, 12.
- Three connected graph families per size: ring, 3-regular graph, and hub-plus-links.
- Total ferromagnetic coupling normalized to 1 for every graph (each edge has J = 1/|E|).
- Temperature grid: 0.05 to 0.40 in increments of 0.01; dimensionless units k_B = 1.
- 12 graph/size combinations, 432 graph-temperature calculations.
- Results aggregated over the three graph families at each size.

## Operational definitions
- Shannon configurational entropy S = -sum p ln p.
- Effective number of populated configurations D_eff = exp(S).
- Mean edge alignment C_edge = mean over edges of <s_i s_j>.
- Normalized entropy S_norm = S/(N ln 2).
- Corridor score = S_norm * C_edge.
- Corridor = temperatures where score is at least 90% of that size's sampled maximum.
- Heat capacity Cv = Var(E)/T^2.

The corridor score is an exploratory operational metric, not a standard thermodynamic observable or a proven universal order parameter.

## Results

| N | Peak T | Score peak | 90% corridor | Cv peak T | D_eff at peak | Edge alignment |
|---:|---:|---:|---:|---:|---:|---:|
| 6 | 0.24 | 0.4405 | 0.19–0.33 | 0.19 | 15.77 | 0.665 |
| 8 | 0.18 | 0.4294 | 0.14–0.24 | 0.14 | 43.87 | 0.631 |
| 10 | 0.14 | 0.4222 | 0.11–0.18 | 0.11 | 107.08 | 0.628 |
| 12 | 0.11 | 0.4198 | 0.09–0.15 | 0.09 | 216.50 | 0.652 |

## Interpretation
A finite-size intermediate corridor appears for all four tested sizes under this chosen metric. Its peak shifts to lower dimensionless temperature as N increases in this fixed-total-coupling design. The corridor is not a universal temperature range: because total coupling is held fixed while the number of edges grows, the per-edge coupling changes with graph size. This normalization itself shifts the apparent temperature scale.

The result supports only a model-specific statement: within this finite family of exact-enumeration Ising systems, a balance between normalized configurational entropy and mean edge alignment has an interior maximum.

## Controls and limitations
- Exact enumeration avoids sampling error for the stated finite models.
- Three graph families per size are not a broad topology ensemble.
- The score is a product of two chosen quantities; other metrics may shift or remove the corridor.
- A zero-coupling control has maximum configurational entropy and zero interaction-defined edge organization, hence zero score.
- These are equilibrium classical spin systems, not quantum spin dynamics, not open-system thermal reservoirs, and not evidence of a universal law.
- Peak and corridor are grid-resolved estimates.

## Next tests
1. Repeat with fixed per-edge J instead of fixed total coupling.
2. Compare graph families separately rather than only averaging.
3. Test alternative corridor metrics and preregister the selection rule.
4. Add a genuine thermal bath only after the equilibrium baseline is stable.

## Reproducibility
Script: experiments/omega_physics_finite_size_corridor_v21.py
