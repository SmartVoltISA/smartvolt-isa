# Ω-PHYSICS v22 — Temperature, Information Diversity and Dynamical Activity

## Research question
Does higher temperature increase dynamical activity because it increases the number/diversity of accessible states? Does greater initial state-space entropy, by itself, increase transition activity when bath temperature is held fixed?

## Model
- Six classical Ising spins: 64 configurations.
- Two connected graph topologies: six-node ring and a connected 3-regular graph.
- Ferromagnetic coupling; total coupling over all edges normalized to 1 per graph.
- Single-spin-flip continuous-time Glauber/heat-bath rates:
  w(s -> s_i flipped) = 1 / [1 + exp(Delta E / T)].
- Attempt-rate scale is 1 per spin; time and temperature are dimensionless, k_B = 1.
- Exact finite-state Markov generator; no Monte Carlo sampling.
- Equilibrium temperature sweep: T = 0.10 to 5.0 at 13 selected values.
- Fixed-bath test: T = 0.20, 0.30, 0.60, 1.0; initial distributions p_alpha(s) proportional to exp[-alpha(E(s)-E_min)], alpha = 0, 0.25, 0.5, 1, 2, 4, 8, 16.
- The initial-distribution parameter alpha is independent of bath temperature.

## Operational measurements
- State entropy S = -sum p ln p.
- Effective number of populated configurations D_eff = exp(S).
- Dynamical activity = expected number of spin flips per unit model time.
- Relaxation gap = magnitude of the slowest nonzero eigenvalue of the Markov generator.
- Initial Shannon entropy derivative dS/dt and KL distance to bath equilibrium are also computed.

## Test A — Equilibrium temperature sweep
Averaged over the two graph topologies:

| T | S (nats) | D_eff | Flip activity/time | Relaxation gap |
|---:|---:|---:|---:|---:|
| 0.10 | 0.8057 | 2.239 | 0.0334 | 0.00159 |
| 0.15 | 1.4122 | 4.137 | 0.3078 | 0.01777 |
| 0.20 | 2.2298 | 9.382 | 0.8223 | 0.05916 |
| 0.25 | 2.8584 | 17.492 | 1.3320 | 0.11865 |
| 0.30 | 3.2596 | 26.054 | 1.7264 | 0.18469 |
| 0.40 | 3.6706 | 39.277 | 2.2151 | 0.30964 |
| 0.60 | 3.9515 | 52.023 | 2.6276 | 0.49150 |
| 0.80 | 4.0446 | 57.096 | 2.7858 | 0.60394 |
| 1.00 | 4.0866 | 59.539 | 2.8615 | 0.67740 |
| 1.50 | 4.1272 | 62.005 | 2.9380 | 0.78101 |
| 2.00 | 4.1412 | 62.877 | 2.9651 | 0.83470 |
| 3.00 | 4.1511 | 63.502 | 2.9845 | 0.88930 |
| 5.00 | 4.1561 | 63.821 | 2.9944 | 0.93342 |

Within this model and temperature interval, equilibrium entropy, transition activity, and relaxation gap all increase with temperature. Activity saturates near the maximum of 3 flips/time for this rate convention.

## Test B — Vary initial entropy at fixed bath temperature
At each fixed bath temperature, alpha changes the initial distribution while leaving the Hamiltonian and bath unchanged. Across the combined two-topology fixed-bath dataset, Pearson correlations between initial S and initial flip activity were:
- T_bath = 0.20: r = 0.9712
- T_bath = 0.30: r = 0.9726
- T_bath = 0.60: r = 0.9736
- T_bath = 1.00: r = 0.9738

For the ring at fixed T_bath = 0.30:
- alpha = 0 (uniform, S = 4.158): activity = 3.000 flips/time.
- alpha = 1 (S = 4.077): activity = 2.601 flips/time.
- alpha = 4 (S = 2.940): activity = 1.490 flips/time.
- alpha = 16 (S = 0.697): activity = 0.587 flips/time.

This supports a positive association between broader initial state distributions and transition activity in this particular family. It does not isolate entropy as the cause: alpha also changes the initial energy distribution and state occupancy. A matched-entropy, different-energy control is needed for causal separation.

## Interpretation
The proposed relationship has partial support:
1. Raising bath temperature increases both equilibrium state diversity and transition activity in this Glauber model.
2. At fixed bath temperature, broader initial distributions also show higher initial flip activity in the tested alpha family.
3. The mechanism is not "information causes motion" in a general sense. Temperature changes transition rates directly through Delta E/T, while the initial distribution changes which transitions are occupied.
4. Activity counts state transitions; it is not literal spatial speed or propagation velocity.
5. The Markov model is classical and phenomenological. It does not establish a quantum or universal law.

## Controls and next work
- Add matched-entropy initial distributions with different mean energies to separate entropy from energy.
- Compare equal-energy initial distributions with different entropies where feasible.
- Track spatial correlation propagation separately from total flip activity.
- Test fixed per-edge coupling versus fixed total coupling.
- Add a thermal-bath quantum model only after the classical kinetic baseline is stable.

## Reproducibility
Script: experiments/omega_physics_temperature_information_activity_v22.py
CSV outputs: experiments/data/omega_v22_equilibrium_temperature.csv and experiments/data/omega_v22_fixed_bath_vary_initial_information.csv
