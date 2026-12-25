# Ω-PHYSICS v23 — Matched-Energy, Different-Entropy Test

## Question
Does a higher initial information entropy increase transition activity when bath temperature and mean energy are held fixed?

## Fixed design
- Six classical Ising spins (64 microstates).
- Bath temperature T = 0.30, dimensionless units, k_B = 1.
- Two connected graph topologies: six-node ring and a six-node 3-regular graph.
- Total ferromagnetic coupling normalized to 1 per graph.
- Single-spin-flip continuous-time Glauber rates.
- For each graph, target mean energy is the equilibrium Gibbs mean energy at T=0.30.
- Linear programming constructs distributions minimizing and maximizing instantaneous transition activity subject to exactly the same normalization and mean-energy constraints.
- A Gibbs distribution at the same temperature provides the maximum-entropy reference for that mean energy.

## Results

| Graph | Distribution | Mean energy | Entropy (nats) | Effective states | Flip activity/time |
|---|---|---:|---:|---:|---:|
| Ring | Minimum activity | -0.528675 | 0.604828 | 1.831 | 1.724114 |
| Ring | Maximum activity | -0.528675 | 0.604828 | 1.831 | 1.724114 |
| Ring | Maximum-entropy Gibbs | -0.528675 | 3.294901 | 26.975 | 1.724114 |
| 3-regular | Minimum activity | -0.510565 | 0.579085 | 1.784 | 1.578048 |
| 3-regular | Maximum activity | -0.510565 | 0.622761 | 1.864 | 1.822041 |
| 3-regular | Maximum-entropy Gibbs | -0.510565 | 3.224197 | 25.133 | 1.728603 |

All three distributions for a given graph have the same mean energy to numerical precision.

## Interpretation
This is an important qualification of the v22 association:
- On the ring, the Gibbs distribution has far greater entropy than the two-state LP distributions, yet all have exactly the same instantaneous activity. Entropy alone does not determine activity.
- On the 3-regular graph, activity varies among distributions with the same mean energy, but the maximum-entropy Gibbs state is not the maximum-activity state.
- The placement of probability across microstates and their local transition rates matters. Mean energy and Shannon entropy alone are insufficient statistics to predict activity.

Thus the strong v22 correlation was not evidence that information entropy itself causes faster dynamics. In that test, changing the initial-distribution parameter also changed energy and microstate occupancy.

## Conclusion
The strong general claim "more information means faster motion" is NOT supported by this matched-mean-energy test. A narrower hypothesis remains viable: the structure of the information distribution across states, together with the transition network, can affect dynamical activity.

## Limitations
- Instantaneous activity is a transition rate, not spatial velocity or information propagation speed.
- Six-spin classical finite-state model; no quantum coherence or physical spatial transport.
- The maximum-entropy Gibbs state is compared with LP-extreme distributions. These differ in detailed microstate occupancy, intentionally demonstrating that entropy is not a complete descriptor.
- Next test: construct matched-energy, matched-entropy distributions with different spatial/correlation structure, then compare activity and propagation.

## Reproducibility
Script: experiments/omega_physics_matched_energy_information_v23.py
CSV: experiments/data/omega_v23_matched_energy_distributions.csv
