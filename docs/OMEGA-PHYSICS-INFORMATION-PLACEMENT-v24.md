# Ω-PHYSICS v24 — Same Energy and Entropy, Different Information Placement

## Question
If temperature, mean energy and Shannon entropy are held fixed, can the placement of probability across microstates relative to the transition network change dynamical activity?

## Model
- Six classical Ising spins; 64 microstates.
- Two graph topologies: six-node ring and six-node 3-regular graph.
- Ferromagnetic coupling normalized to total J = 1 per graph.
- Bath temperature T = 0.30; k_B = 1.
- Continuous-time single-spin Glauber rates w = 1 / [1 + exp(Delta E/T)].
- Exact finite-state calculation; no Monte Carlo.
- Four placement-strength parameters eta = 0.5, 1, 2, 4.

## Construction
For each graph and eta:
1. Start from Gibbs probabilities to define the probability mass of each energy shell.
2. Within each energy shell, construct a nonuniform multiset of probabilities biased by local transition activity.
3. Assign the same probability multiset in two opposite ways: high probability to high-activity states (aligned), or high probability to low-activity states (anti-aligned).
4. Since each energy shell retains the same total probability and the same multiset of probabilities, the pair has identical normalization, mean energy, and Shannon entropy. Only the assignment of probabilities to microstates differs.

## Results

### Ring
For every eta, aligned and anti-aligned distributions have identical activity:
1.724113612 flips per model time.
This is expected from the ring's high symmetry: within each energy shell, the single-spin flip activity is constant across configurations.

### 3-regular graph

| eta | Mean energy (both) | Entropy (both) | Aligned activity | Anti-aligned activity | Difference |
|---:|---:|---:|---:|---:|---:|
| 0.5 | -0.510565 | 3.188757 | 1.737310 | 1.725639 | 0.011671 |
| 1 | -0.510565 | 3.144939 | 1.740688 | 1.724334 | 0.016354 |
| 2 | -0.510565 | 3.108166 | 1.742252 | 1.723671 | 0.018581 |
| 4 | -0.510565 | 3.100143 | 1.742446 | 1.723581 | 0.018864 |

The largest aligned/anti-aligned activity difference is about 1.09% of the anti-aligned activity at eta=4.

## Interpretation
This is evidence, within this model, that the placement of probability among microstates relative to the transition network can change instantaneous dynamical activity even when mean energy and Shannon entropy are matched.

The ring control shows that this effect is not automatic: a symmetric topology can erase the distinction. The 3-regular graph's heterogeneous local environments permit the placement effect.

This does NOT show that abstract information causes motion. The probability distribution is a physical ensemble over microstates, and the transition rates are determined by the specified Glauber dynamics. The result says entropy and mean energy alone do not fully determine activity; higher-order distributional structure and topology matter.

## Limitations
- Six-node classical Ising system, one temperature, two graph families.
- Activity is the expected number of spin flips per model time, not spatial velocity or signal propagation speed.
- Placement is explicitly constructed to correlate probability with local flip activity; it is a controlled mechanism test, not a natural preparation model.
- No quantum coherence, spatial metric, relativistic signal propagation, or cosmological expansion is represented.

## Next test
Track the time evolution of mutual information and connected correlations after matched-pair initializations. Determine whether the initial placement effect persists, decays, or reverses, and measure propagation across graph distance separately from total flip activity.

## Reproducibility
Script: experiments/omega_physics_information_placement_v24.py
Data: experiments/data/omega_v24_same_energy_entropy_placement.csv
