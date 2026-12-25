# Ω-PHYSICS v18 — Thermal Initial States and Information Records

## Status
Computational screening experiment completed in a separate Python runtime. The repository script is a reproducibility artifact; it was created and then read back from GitHub, but was not independently executed from the repository environment.

## Question
How does the temperature of an initially thermalized spin environment affect the distinguishability of two conditional environmental branches, globally and on an accessible subsystem?

## Model
- Six spin-1/2 environment nodes.
- Four connected, non-isomorphic graph classes with degree sequence [3, 3, 2, 2, 2, 2].
- Isotropic Heisenberg environment Hamiltonian; total edge coupling normalized to 1 for each graph.
- A two-branch conditional perturbation acts on node 0: H± = H_E ± (g/2) Z_0, with g = 1.
- Initial environment state is Gibbs state rho(T) = exp(-H_E/T)/Z; at T=0 the ground-space projector is used.
- Dimensionless units: k_B = 1, coupling scale J_total = 1.
- Temperatures: 0, 0.1, 0.5, 2, 10.
- 13 time points over [0, 2π].
- Accessible subsystem: nodes [0, 1, 2].

## Measurements
Root fidelity F(rho+, rho-) is calculated for:
1. the complete six-node environment;
2. the reduced state of the accessible three-node subsystem.

Here a higher fidelity means the two conditional branch states are less distinguishable. It does NOT, by itself, mean that the original system's coherence or recovery quality is higher.

## Results

| T | Mean energy E | Mean entropy S (nats) | Global branch fidelity | Local branch fidelity |
|---:|---:|---:|---:|---:|
| 0 | -0.386662 | 0.000000 | 0.639289 | 0.907191 |
| 0.1 | -0.244933 | 3.037699 | 0.861087 | 0.941761 |
| 0.5 | -0.055484 | 4.102882 | 0.991843 | 0.996603 |
| 2 | -0.013545 | 4.155484 | 0.999498 | 0.999790 |
| 10 | -0.002685 | 4.158749 | 0.999980 | 0.999992 |

Negative control: with no conditional branch coupling, the two branch states coincide and root fidelity is 1.000000000000.

## Interpretation
In this specific closed-system model, increasing the initial thermal mixing makes the two conditional branch states progressively less distinguishable, both globally and on the selected accessible subsystem. At high temperature the Gibbs state approaches the maximally mixed state, which is invariant under unitary evolution; this explains the approach of the branch fidelity to 1.

This is NOT evidence that heating improves quantum memory. The observed trend is primarily a consequence of the mixed initial state and the chosen branch-fidelity metric. The model does not yet include a physical heat bath, dissipation, stochastic thermal transitions, or a system-level recovery protocol.

## Limitations and next tests
1. Rotate the record node and accessible subsystem across all six positions to remove the fixed-node bias.
2. Compare graph classes with different spectra while retaining the same degree sequence and total coupling.
3. Add a thermal reservoir / Lindblad dynamics and compare with this closed-system Gibbs-initial-state baseline.
4. Measure system coherence, mutual information, entropy production, and an explicit recovery fidelity separately.
5. Include a no-interaction control and a zero-temperature ground-space degeneracy check.

## Conclusion
Thermal mixing strongly changes branch distinguishability in the current model. It does not yet establish a beneficial thermodynamic regime for information recovery. The next experiment must introduce a genuine open-system thermal bath and a separately defined recovery task.

## Reproducibility
Script: experiments/omega_physics_thermal_initial_states_v18.py
