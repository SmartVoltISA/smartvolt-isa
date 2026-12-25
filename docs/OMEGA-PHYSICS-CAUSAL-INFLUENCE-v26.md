# Ω-PHYSICS v26 — Causal influence propagation

**Status:** exploratory finite-state computational experiment.  
**Model:** classical six-spin ferromagnetic Ising system with continuous-time single-spin Glauber dynamics.  
**Purpose:** distinguish causal influence from raw activity and pairwise correlation.

## Question

If one node is externally set to +1 or -1, how does that intervention affect the later state distributions of other nodes? Does the graph topology or bath temperature change the spatial and temporal pattern of influence?

## Construction

- Six binary spins, 64 microstates.
- Two connected topologies: a six-node ring and a six-node 3-regular prism graph.
- Ferromagnetic Ising energy, with total edge coupling normalized to 1 separately for each graph.
- Glauber flip rate: w(s→sᵢ) = 1 / [1 + exp(ΔE/T)], with kB=1.
- Exact continuous-time Markov evolution using the full 64-state generator and matrix-exponential action.
- Temperatures: T = 0.2, 0.3, 0.6, 1.0.
- Observation window: t ∈ [0,8], 81 equally spaced samples.

## Intervention and causal measure

For each graph and temperature, the untouched five spins are initialized from the five-spin marginal of the Gibbs equilibrium distribution. Two matched initial ensembles are constructed with exactly the same distribution over those five spins; only spin 0 is set to +1 in one ensemble and −1 in the other.

For each node i, the influence is the total-variation distance between its two one-node marginal distributions:

Dᵢ(t) = ½ Σₛ∈{-1,+1} |P₊(sᵢ,t) − P₋(sᵢ,t)|.

This is an intervention contrast within the specified model. It is not mutual information, not a particle velocity, and not a relativistic signal speed.

## Main results

1. The intervention begins with unit influence at node 0 and zero marginal influence at every other node.
2. Influence appears on other nodes after the dynamics begin. In the ring at T=0.2, the mean peak influence is about 0.198 at graph distance 1, 0.107 at distance 2, and 0.097 at distance 3. Peak times move later with graph distance (about 1.4, 4.5, and 5.9 model-time units).
3. The prism topology has a different distance structure: at T=0.2, mean peak influence is about 0.140 at distance 1 and 0.097 at distance 2. The same graph distance does not guarantee identical influence because node positions and paths differ.
4. Increasing T reduces the late-time intervention contrast. For example, in the ring, mean influence at t=8 at distance 1 falls from about 0.098 at T=0.2 to 0.00091 at T=1.0. The intervention becomes less distinguishable as the finite Markov process relaxes.
5. At low temperature, relaxation is slower and a residual contrast remains at t=8. This is a finite observation-window result, not evidence of permanent memory.

## Interpretation

The experiment supports a limited statement: in this finite classical model, causal influence depends on the interaction graph and the system's relaxation regime. Topology shapes where and when an intervention becomes detectable; temperature changes the magnitude and persistence of the contrast.

It does **not** establish a universal propagation law. The chosen Glauber process is a stochastic local-update model. Its rates do not enforce relativistic causality, and graph distance is not physical distance. No value in this experiment can be interpreted as c or compared directly with the speed of light.

## Limitations and next tests

- Only six spins and two graph families were tested.
- Coupling normalization fixes total J, so per-edge coupling differs between graph families (six ring edges versus nine prism edges).
- Only one intervention node was used.
- A finite time horizon can make slow relaxation look like persistent influence.
- The model has no spatial embedding, field equations, or relativistic light cone.

Next validation steps: repeat across intervention nodes; expand graph sizes and topology classes; vary coupling normalization (fixed total coupling versus fixed per-edge coupling); extend the time horizon; and compare against randomized or uncoupled controls. A separate relativistic field model is required to investigate a light-cone bound.

## Reproducibility

Run `experiments/omega_physics_causal_influence_v26.py` with NumPy, SciPy, and pandas. The script writes the node-level results to `experiments/data/omega_v26_causal_influence.csv`.
