# Ω-PHYSICS v14 — Weighted graph ensemble and structural recovery

**Status:** fixed-seed numerical study; four-node environment; all graph coupling budgets normalized.

## Research question

After controlling total interaction strength, do graph structure, edge-weight distribution, and initial record location still affect local recovery? Are the effects stable across random connected graphs, or are they isolated examples?

## Model

- One system qubit S starts in \(|+\rangle\).
- Four environment qubits start in \(|0000\rangle\).
- A controlled \(R_y(\theta)\), \(\theta=\pi/2\), writes a record into one selected environment node.
- The environment evolves under the weighted isotropic Heisenberg graph Hamiltonian:

\[
H_E=\sum_{(i,j)\in E}\frac{w_{ij}}{4}
(X_iX_j+Y_iY_j+Z_iZ_j).
\]

- Total coupling budget is fixed: \(\sum_{(i,j)\in E}w_{ij}=1\).
- Only the original record node is accessible for the fixed inverse record operation.
- All four initial record positions are evaluated.
- Time average uses 81 equally spaced samples over \([0,2\pi]\), including both endpoints.

Metrics:
- mean fixed-recovery visibility over time and record placements;
- mean of each placement's minimum visibility over the sampled time interval;
- mean root-fidelity upper bound from the inaccessible three-node remainder.

## Canonical graph results

| Graph | Edges | Mean visibility | Mean time-minimum | Mean bound |
|---|---:|---:|---:|---:|
| Path4 | 3 | 0.809949 | 0.568427 | 0.901231 |
| Star4 | 3 | 0.836053 | 0.670873 | 0.926288 |
| Cycle4 | 4 | 0.828813 | 0.559017 | 0.917454 |
| Complete4 | 6 | 0.839329 | 0.544862 | 0.941975 |

These are averages over all four possible record nodes. The star's central and leaf placements differ substantially: its central-node time-average visibility is about 0.606, while each leaf placement is about 0.913. A graph-level mean alone therefore hides placement sensitivity.

## Random connected graph ensemble

A deterministic pseudo-random ensemble of 24 connected four-node graphs was generated with seed 20261225. Each graph has 3-5 edges. Positive edge weights are drawn from a Dirichlet distribution and normalized to sum to 1. Every record node is evaluated.

| Statistic across 24 graphs | Mean time-and-placement visibility |
|---|---:|
| Ensemble mean | 0.818449 |
| Sample standard deviation | 0.010802 |
| Minimum graph mean | 0.797933 |
| Maximum graph mean | 0.852167 |
| Mean of graph/placement time minima | 0.599718 |
| Mean root-fidelity bound | 0.909462 |

The range across this small, fixed-seed ensemble is not a universal law. It is evidence that non-identical connected weighted graphs can produce measurably different recovery profiles under the same total coupling budget.

## Findings

1. **Topology and weights still matter under equal total coupling.** Canonical graph means differ, though the differences are modest.
2. **Record placement can matter as much as graph family.** The star graph's central node is much less recoverable than its leaves under the same dynamics.
3. **Time averages and worst-time behavior tell different stories.** Complete4 has the highest mean visibility among the four canonical graphs, but also a relatively low average of placement-specific minima.
4. **The random ensemble is relatively concentrated in its mean metric but not in its worst-time metric.** Its mean-visibility standard deviation is about 0.0108, while the mean of minima is much more variable.
5. **No monotonic “more edges = more/less memory” rule is supported.** The dynamics depend on topology, weighted spectrum, placement, and time.

## Controls

The script checks:
- every graph has the same total coupling budget;
- all record placements recover perfectly at zero evolution time;
- fixed local recovery never exceeds the root-fidelity bound of the inaccessible subsystem;
- the fixed-seed random ensemble reproduces the reported summary.

The root-fidelity bound is based on the two conditional reduced states of the inaccessible nodes. It bounds the best overlap attainable by a suitable operation on the accessible purification subsystem; the reported fixed inverse operation need not attain it.

## Limits

This is a small, closed, noiseless, four-environment-qubit model with exact unitary control and isotropic Heisenberg edges. The random ensemble is small and uses one fixed seed. Time averages are sampled on a finite grid, not analytically integrated. Equalizing the sum of edge weights does not equalize graph spectra, degree distributions, or all local energy scales. Results do not establish a universal graph law or a new physical theory.

## Next test

V15 should test robustness: increase environment size, repeat over multiple independent random seeds, compare different weight distributions, and test alternative interaction models. Preregister metrics and controls before expanding the claim.
