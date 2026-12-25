# Ω-PHYSICS v17 — Degree-sequence-stratified graph classes

**Status:** numerical study on 13 non-isomorphic connected six-node graph classes; no-interaction negative control.

## Preregistered question

When node count, degree sequence, and total edge-coupling budget are controlled, how much does rewiring affect local recovery? Do the conclusions depend on using a graph ensemble with many labeled duplicates?

## Protocol

- Six environment qubits; \(\theta=\pi/2\).
- Three degree sequences:
  - \([3,3,2,2,1,1]\): 4 non-isomorphic connected graph classes;
  - \([3,3,2,2,2,2]\): 4 classes;
  - \([4,4,3,3,2,2]\): 5 classes.
- The 13 graphs are connected unlabeled representatives from NetworkX graph atlas.
- All edges within a graph have equal weight, normalized so \(\sum_e J_e=1\).
- Isotropic Heisenberg interaction on each edge.
- Record written separately into each of six nodes; only that node is accessible for fixed inverse recovery.
- 21 equally spaced times over \([0,2\pi]\).
- Negative control: identical record/recovery operations with \(H_E=0\).

Primary outcomes:
1. mean visibility across record placements and time;
2. mean of the six placement-specific minimum visibilities over sampled time.

## Results

| Degree sequence | Classes | Mean visibility | Range of class means |
|---|---:|---:|---:|
| [3,3,2,2,1,1] | 4 | 0.907845 | 0.906784–0.908832 |
| [3,3,2,2,2,2] | 4 | 0.917058 | 0.915877–0.917956 |
| [4,4,3,3,2,2] | 5 | 0.922747 | 0.922335–0.923413 |

Across all 13 graph classes:
- overall mean visibility: 0.916411;
- between-class sample SD: 0.006477;
- range of class means: 0.906784–0.923413;
- mean of placement-specific time minima: 0.766378;
- mean across-placement SD: 0.040191.

Exploratory correlations across these 13 graph classes:
- average clustering vs mean visibility: \(r=0.4010\);
- algebraic connectivity \(\lambda_2\) vs mean visibility: \(r=0.8695\).

These correlations are descriptive only. There are only three degree-sequence strata, 13 graph classes, and 21 sampled times. They do not establish causation or a universal relation.

## Negative control

With \(H_E=0\), mean visibility and the mean of placement-specific minima are both exactly 1.0. This verifies that the observed reduction is due to environment evolution in the chosen model, not to the record/recovery operations alone.

## Interpretation

1. Within each degree-sequence stratum, different non-isomorphic topologies produce small but nonzero differences in mean recovery.
2. Across degree-sequence strata, means differ more, but degree distribution, edge count, and spectral structure change together; those effects are not isolated here.
3. Worst-time behavior and placement sensitivity remain more pronounced than differences in graph means.
4. The exploratory positive correlation with \(\lambda_2\) is a candidate for a targeted follow-up, not a proven rule.

## Limits

Small closed noiseless six-qubit environment, exact control, three selected degree sequences, 13 graph classes, uniform edge weights within each graph, one total coupling budget, and finite time sampling. The graph atlas representatives are not a random sample of all possible graphs. No error bars over independent physical noise realizations are present.

## Next test

V18 should isolate spectral structure from degree sequence using matched graph pairs, vary edge-weight distributions at fixed topology, and increase temporal resolution. The primary metric should be preregistered as mean visibility or a robust lower quantile, with the other treated as secondary.
