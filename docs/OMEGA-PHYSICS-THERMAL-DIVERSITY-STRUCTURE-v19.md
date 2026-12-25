# Ω-PHYSICS v19 — Thermal Diversity vs Relational Structure

## Status and scope
A six-spin, closed-system computational screening experiment was executed in a separate Python runtime. The script below is a reproducibility artifact; it was committed and read back from GitHub, but was not independently executed from the repository environment. No physical thermal reservoir is modeled.

## Question
As temperature increases, does the accessible thermal state space expand while relational correlations and resistance to a fixed local perturbation weaken?

## Fixed design
- Four connected, non-isomorphic six-node graphs with identical degree sequence [3, 3, 2, 2, 2, 2].
- Spin-1/2 nodes with isotropic Heisenberg interaction.
- Total edge coupling normalized to 1 for each graph.
- Gibbs initial state rho(T) = exp(-H/T)/Z; k_B=1.
- At T=0 use the projector onto the ground subspace, normalized by its dimension.
- Temperatures: 0, 0.1, 0.5, 2, 10.
- Fixed local quench: Hq = H + 0.35 Z_0; evolution time pi/3.
- All 4 graph classes included equally.

## Metrics
- S: von Neumann entropy (nats).
- Effective state count: exp(S).
- Total correlation: sum_i S(rho_i) - S(rho), a measure of global dependence among subsystems.
- Mean pair mutual information over all 15 node pairs.
- Number of pairs with mutual information > 0.001 nats.
- Quench response: trace distance between initial thermal state and its state after the fixed local quench. It measures response to this specified perturbation, not generic robustness.

## Results (means over four graph classes)

| T | S | exp(S) | Total correlation | Mean pair MI | Pairs MI > 0.001 | Quench trace distance |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.000000 | 1.000000 | 4.158883 | 0.272114 | 11.00 | 0.357654 |
| 0.1 | 3.037699 | 21.287315 | 1.121185 | 0.074773 | 13.50 | 0.219623 |
| 0.5 | 4.102882 | 60.514565 | 0.056001 | 0.003696 | 7.00 | 0.047074 |
| 2 | 4.155484 | 63.782859 | 0.003399 | 0.000226 | 0.00 | 0.011351 |
| 10 | 4.158749 | 63.991402 | 0.000134 | 0.000009 | 0.00 | 0.002243 |

Infinite-temperature control: maximally mixed state I/64 has zero trace-distance response to any unitary quench (0.000000000000).

## Interpretation
Within this particular model, increasing temperature expands the effective number of populated states from 1 to nearly 64. At the same time, global total correlation and average pair mutual information fall sharply. The fixed local-quench response also decreases because the high-temperature state approaches I/64, which is invariant under unitary evolution.

This supports a precise distinction:
- thermal/microstate diversity increases;
- relational organization, as measured here by correlations, decreases;
- reduced response to a unitary perturbation at high temperature is not evidence of a better memory; it can simply reflect the near-maximally-mixed state.

The pair-count metric is non-monotonic at low temperature: weak correlations can appear across more pairs before strong correlations collapse. It must not be interpreted as a direct count of independent structures.

## Limits
1. Only four graph classes, six spins, one fixed local quench, and a closed system.
2. No bath, heat current, dissipation, stochastic transitions, or entropy production.
3. A Gibbs state at T=0 can be degenerate; the script uses the normalized ground-space projector.
4. The effective state count exp(S) is a thermal state-space measure, not a count of stable macroscopic structures.
5. The quench trace distance is a protocol-specific response, not a universal stability index.

## Next experiment
Introduce a genuine thermal bath (e.g. a thermal Lindblad generator satisfying detailed balance), measure heat flow and entropy production, and test whether graph topology changes the trade-off between thermal diversity and retained correlations under matched bath temperature and coupling.

## Reproducibility
Script: experiments/omega_physics_thermal_diversity_structure_v19.py
