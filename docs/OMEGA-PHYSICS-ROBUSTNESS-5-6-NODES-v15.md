# Ω-PHYSICS v15 — Robustness at 5–6 environment nodes

**Status:** numerical experiment executed in Python; results summarized across 12 fixed-seed graph instances and two interaction models.

## Preregistered comparison

- Environment sizes: N=5 and N=6.
- Three independent graph seeds per size and weight mode.
- Connected graphs with N+1 edges.
- Two weight modes: uniform and heterogeneous.
- Total coupling budget: sum(w_e)=1 for every graph.
- All N possible initial record locations evaluated.
- 41 time samples over [0, 2π], inclusive.
- Main model: isotropic Heisenberg edges.
- Control model: Ising ZZ edges on the exact same graphs.
- Record operation: controlled Ry(π/2); recovery acts only on the record node.

The Ising ZZ model is a control with a different interaction structure, not a null model with no dynamics.

## Results

Means below average over graph seeds and record placements. The placement SD is the average within-graph standard deviation across record-node mean visibilities. The time-minimum metric averages each placement's minimum sampled visibility.

| N | Weights | Heisenberg mean | Placement SD | Mean time minimum | Mean bound |
|---:|---|---:|---:|---:|---:|
| 5 | Uniform | 0.88205 | 0.00364 | 0.67284 | 0.95253 |
| 5 | Heterogeneous | 0.86959 | 0.01216 | 0.74546 | 0.92428 |
| 6 | Uniform | 0.91473 | 0.00387 | 0.75923 | 0.96441 |
| 6 | Heterogeneous | 0.88767 | 0.01027 | 0.74407 | 0.93742 |

### Interaction-model control

| N | Weights | Heisenberg mean | Ising ZZ mean |
|---:|---|---:|---:|
| 5 | Uniform | 0.88205 | 0.92821 |
| 5 | Heterogeneous | 0.86959 | 0.89817 |
| 6 | Uniform | 0.91473 | 0.94920 |
| 6 | Heterogeneous | 0.88767 | 0.93023 |

The Ising control gives higher average recovery for these specific settings, but it is not a universal ordering: it reflects the different dynamics and chosen initial states.

## Findings

1. Heterogeneous edge weights reduce the mean recovery metric relative to uniform weights in all four size/mode aggregate comparisons in this small sample.
2. Heterogeneous weights increase variation across record placements, especially for N=5.
3. The N=6 mean is higher than N=5 in both weight modes in this sample. This does not prove that larger environments generally improve recovery: graph sampling, degree patterns, finite-time window, and dynamics all change.
4. The Ising ZZ control differs systematically from Heisenberg dynamics, showing that the observed recovery profiles are not determined by graph topology alone.
5. The mean and worst-time metrics can move differently. Heterogeneous N=5 has lower mean recovery but a higher mean of placement-specific time minima than uniform N=5.

## Validation

The executed Python model checks:
- equal total edge-weight budget;
- perfect recovery at t=0 for every record placement;
- fixed local recovery does not exceed the root-fidelity bound of the inaccessible subsystem;
- both interaction models use the same graph instances.

## Limits

Only 12 graph instances were sampled (3 seeds per size and weight mode), and each time average uses a 41-point grid. The two interaction models are ideal, closed, noiseless finite spin systems. Results are exploratory, not a universal law. More seeds, larger graphs, edge-count stratification, and uncertainty intervals are needed before stronger claims.

## Next test

V16: increase ensemble size and seeds, stratify by edge count and degree sequence, add a no-environment-coupling negative control, and preregister graph-level statistics before evaluating the ensemble.
