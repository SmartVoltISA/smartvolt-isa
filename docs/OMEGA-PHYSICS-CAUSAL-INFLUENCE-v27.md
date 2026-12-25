# Ω-PHYSICS v27 — Scale, intervention location, topology and coupling normalization

**Status:** executed exact finite-state computational experiment; exploratory model, not a physical law.

## Question

Does the causal influence of a local intervention persist when graph size, source location, topology, temperature, and coupling normalization are changed?

## Model and method

- Classical ferromagnetic Ising spins with single-spin continuous-time Glauber updates.
- Exact state-space evolution with sparse Markov generator and matrix-exponential action.
- Sizes N = 8, 10, 12 for ring, 3-regular circulant, and hub-plus-periphery-ring graphs.
- Additional N = 16 runs for ring and 3-regular circulant at T = 0.3.
- Temperatures T = 0.2, 0.3, 0.6 for N = 8, 10, 12.
- Two coupling conventions: fixed total edge coupling J_total = 1 (so J_edge = 1/number_of_edges), and fixed edge coupling J_edge = 1.
- For the hub graph, the intervention was placed both at the hub (node 0) and at a peripheral node (node 1), for N = 8 and 12 at T = 0.3.
- Observation interval t = 0…8, 17 equally spaced samples.
- Total computed node records: 684. A separate zero-coupling control was run.

For a chosen source node, two initial ensembles have exactly the same marginal distribution over all other spins; only the source spin is clamped to +1 or −1. At each node i, influence is the total-variation distance between its two one-node marginal distributions:
D_i(t) = ½ Σ_s |P_+(s_i,t) − P_−(s_i,t)|.

## Results

### 1. Size scaling depends strongly on coupling normalization

For a ring at T = 0.3, mean nearest-neighbor peak influence:

| N | Fixed total J_total=1 | Fixed edge J_edge=1 |
|---:|---:|---:|
| 8 | 0.13294 | 0.21904 |
| 10 | 0.11181 | 0.21904 |
| 12 | 0.09582 | 0.21904 |
| 16 | 0.07391 | 0.21904 |

The apparent decline with system size under fixed-total normalization is largely entangled with weaker individual edges: J_edge becomes 1/N for a ring. Under fixed-edge normalization, the nearest-neighbor peak is essentially unchanged across these sizes. Therefore size alone cannot be credited with the decline.

### 2. Source location matters in a heterogeneous graph

For the hub-plus-ring graph at T = 0.3 and fixed-total normalization:
- N=8, hub as source: mean peak influence on its neighbors = 0.10627.
- N=8, peripheral node as source: mean peak influence at distance 1 = 0.08242; at distance 2 = 0.02726.
- N=12, hub as source: mean peak influence on neighbors = 0.06440.
- N=12, peripheral source: distance 1 = 0.05506; distance 2 = 0.00920.

The source role and graph position change the influence pattern. These are averages over nodes at the specified graph distance, not universal node laws.

### 3. Temperature and topology interact with coupling strength

For N=12 ring, fixed-total normalization, nearest-neighbor peak influence declines from 0.13294 at T=0.2 to 0.09582 at T=0.3 and 0.05028 at T=0.6. But with fixed-edge normalization, the corresponding values remain near 0.219 across these temperatures. In the 3-regular graph with fixed-edge J=1, the low-temperature dynamics become strongly slow/frozen over this finite observation window and distant influence is tiny. The effect is not a simple universal “higher temperature means faster propagation” rule.

### 4. Negative control

With all spin-spin couplings set to zero, the intervention remains detectable at the source but produces exactly zero marginal influence at every other node in the numerical calculation. This is the expected control: no interaction, no transfer of intervention influence.

## Interpretation

The strongest robust conclusion is methodological: measured influence depends jointly on graph topology, source location, temperature, coupling scale, and observation window. The normalization comparison exposed a confound in interpreting size trends. The negative control supports the causal interpretation within this specified Markov model.

This is not a model of relativistic fields. Graph distance is not physical distance; Glauber update rates do not impose a light cone. No propagation speed here can be identified with the speed of light.

## Limitations

- Small finite graphs; no thermodynamic-limit result.
- One source intervention per node role, not exhaustive over all source positions for every graph.
- Peaks at the end of the t=8 window are right-censored: the true maximum may occur later.
- Fixed-edge and fixed-total conventions describe physically different parameter scalings.
- The model is classical and stochastic, not quantum or relativistic.

## Reproducibility

Run `experiments/omega_physics_causal_influence_v27.py` with NumPy, SciPy, and pandas. It writes node-level data and the uncoupled-control table to CSV.
