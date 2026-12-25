# Ω-PHYSICS v13 — Normalized graph coupling and record placement

**Status:** corrected numerical model; code includes dense time sweeps and indexing/fidelity controls.

## Question

After equalizing the total interaction-strength budget, does graph topology still affect local recovery? Does the initial location of the record matter?

## Fair comparison

For each graph, total coupling is fixed at \(J_{\mathrm{total}}=1\), distributed equally over its edges:

\[
J_{\mathrm{edge}}=\frac{J_{\mathrm{total}}}{|E|}.
\]

Thus the two-node edge has edge coupling 1, the three-node chain has 1/2 per edge, and the triangle has 1/3 per edge. This controls the sum of edge couplings, though it does not make all spectral properties or degrees identical.

The system starts in \(|+\rangle\). A controlled \(R_y(\theta)\), with \(\theta=\pi/2\), writes the record into one chosen environment node. The environment evolves under the isotropic Heisenberg graph Hamiltonian. Only the original record node is accessible for the fixed inverse operation.

## Results

Selected results (visibility, with optimal local bound in parentheses):

| Graph / record location | t=π/4 | t=π/2 | t=π | t=2π |
|---|---:|---:|---:|---:|
| Edge, either node | 0.9435 (0.9627) | 0.7906 (0.8660) | 0.5000 (0.7071) | 1.0000 (1.0000) |
| Chain, endpoint | 0.9857 (0.9905) | 0.9454 (0.9636) | 0.8192 (0.8792) | 0.6872 (0.7817) |
| Chain, center | 0.9618 (0.9811) | 0.8518 (0.9289) | 0.4912 (0.7878) | 0.7454 (0.8819) |
| Triangle, any node | 0.9829 (0.9915) | 0.9326 (0.9669) | 0.7454 (0.8819) | 0.3333 (0.7454) |

The no-recovery visibility remains \(1/\sqrt2\) for all graphs and times, because common unitary evolution of the full environment preserves the overlap of its two conditional branch states.

## Findings

1. **Topology still matters after coupling normalization.** At \(t=\pi/2\), the endpoint record in the chain gives 0.9454, while the triangle gives 0.9326. Differences are smaller than in the unnormalized comparison, but they remain.
2. **Record placement matters.** In the chain at \(t=\pi\), endpoint placement gives 0.8192 while center placement gives 0.4912.
3. **More edges do not imply monotonically worse recovery.** The curves have recurrences and interference; the ranking changes with time.
4. **Total coupling alone is not a complete descriptor.** Degree distribution, graph spectrum, symmetry, record location, and evolution time remain relevant.

## Correction to v12

An audit found an indexing error in the construction of the conditional branch vector used for the v12 optimal-recovery fidelity bound. The fixed-recovery visibility calculation was not affected, but the previously reported v12 optimal-bound values should not be relied upon. This version corrects the node-to-bit mapping and adds a Bell-state/root-fidelity sanity control.

## Validation

The accompanying script checks:
- equal total coupling normalization;
- correct record placement for each selected node;
- perfect recovery at zero environment-evolution time;
- invariant full-environment overlap \(1/\sqrt2\);
- fixed recovery does not exceed the corrected root-fidelity bound;
- 101 time points over \([0,2\pi]\) for every selected record placement.

## Limits

Small, closed, noiseless spin systems with exact coherent control; identical isotropic edge interactions; no bath or measurement noise. Equalizing the sum of edge couplings does not equalize graph spectra or all local interaction environments. These results are model-specific and do not establish a universal law.

## Next experiment

V14: vary edge weights and initial record placement independently, then compare time-averaged recovery, recurrence period, and integrated information leakage. Include randomized graphs and negative controls.
