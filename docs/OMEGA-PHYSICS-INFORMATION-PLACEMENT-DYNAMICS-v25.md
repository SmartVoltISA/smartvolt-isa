# Ω-PHYSICS v25 — Time Evolution of Information Placement

## Question
Do two initial distributions with identical mean energy and Shannon entropy but different placement of probability across microstates evolve differently? If so, how long do differences in activity and pair correlations persist?

## Model
- Six classical Ising spins (64 states), dimensionless bath temperature T = 0.30, k_B = 1.
- Two graphs: six-node ring and connected 3-regular graph (fixed seed 20261225).
- Ferromagnetic total coupling normalized to 1 per graph.
- Single-spin-flip continuous-time Glauber rates.
- Exact Markov propagation using expm_multiply, 51 time points from 0 to 5.
- For each graph, aligned and anti-aligned initial distributions have identical probability mass in every energy shell and the same within-shell probability multiset. Thus normalization, mean energy and Shannon entropy match exactly.
- The probability multiset is assigned in opposite order relative to state-specific total flip activity.

## Initial matched conditions

| Graph | Mean energy | Entropy | Initial activity aligned | Initial activity anti-aligned |
|---|---:|---:|---:|---:|
| Ring | -0.528675 | 3.294901 | 1.724114 | 1.724114 |
| 3-regular | -0.510565 | 3.108166 | 1.742252 | 1.723671 |

## Time evolution: 3-regular graph

| Time | Activity aligned | Activity anti-aligned | MI at distance 2 aligned | MI at distance 2 anti-aligned |
|---:|---:|---:|---:|---:|
| 0 | 1.742252 | 1.723671 | 0.099300 | 0.070299 |
| 0.5 | 1.706282 | 1.733972 | 0.087129 | 0.072319 |
| 1 | 1.704650 | 1.733702 | 0.081974 | 0.072953 |
| 2 | 1.714437 | 1.730896 | 0.077580 | 0.073369 |
| 5 | 1.726733 | 1.728816 | 0.074335 | 0.073760 |

The initial activity ordering reverses during relaxation. The difference in mean pair mutual information at graph distance 2 decreases from 0.029002 at t=0 to 0.000574 at t=5. The aligned distribution starts with stronger distance-2 correlations, but the gap largely decays.

## Ring control
The two initial distributions are identical to numerical precision because the ring's symmetry makes the single-spin flip activity constant within each energy shell. They remain stationary under the chosen dynamics. Entropy, activity and pair mutual information are equal throughout.

## Interpretation
- Information placement relative to the transition network changes transient dynamics in the 3-regular graph even when initial mean energy and entropy match.
- The effect is not universal: the symmetric ring control shows no difference.
- The initial activity difference does not persist monotonically; it reverses and then approaches zero.
- Distance-2 pair mutual information differences decay substantially during relaxation.
- This is redistribution and relaxation within a classical Markov model, not evidence of superluminal information propagation or literal spatial velocity.

## Important correction to v24
The v25 construction explicitly verifies that aligned and anti-aligned pairs have the same entropy as well as the same mean energy. This provides the clean matched pair used for the time-evolution test. The v24 CSV contained an earlier inconsistent anti-aligned entropy entry; v25 is the corrected construction and should be used for this comparison.

## Limitations
- Six-node finite classical model, one bath temperature, two graph topologies.
- Pair mutual information measures statistical dependence, not directed information flow or propagation speed.
- No quantum coherence, spatial metric, relativistic signal propagation, or physical heat reservoir.
- The graph-distance comparison is static graph distance; the model has no embedded physical geometry.

## Next test
Compare matched initial states with the same energy and entropy but different pairwise correlation profiles while also controlling the distribution of local flip rates. Then test larger graphs and multiple temperatures. This separates information placement from simple local activity bias.

## Reproducibility
Script: experiments/omega_physics_information_placement_dynamics_v25.py
Data: experiments/data/omega_v25_information_placement_dynamics.csv
