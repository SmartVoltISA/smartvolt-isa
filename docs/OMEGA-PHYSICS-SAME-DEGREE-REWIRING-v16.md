# Ω-PHYSICS v16 — Same-degree rewiring and negative control

**Status:** numerical study on 24 deterministic connected graph rewires; six environment qubits; no-interaction negative control.

## Question

Does graph structure affect local recovery when node count, degree sequence, edge count, and total coupling are held fixed? Does the result survive a no-interaction control?

## Preregistered comparison

- Environment size: \(N=6\).
- Degree sequence for every graph: \([3,3,2,2,2,2]\).
- Number of edges: 7.
- Total coupling budget: 1; each edge has \(J_e=1/7\).
- Interaction: isotropic Heisenberg exchange on every edge.
- Initial record: controlled \(R_y(\pi/2)\) into each environment node in turn.
- Recovery: only the record node is accessible; apply the inverse controlled rotation.
- Time grid: 41 equally spaced points on \([0,2\pi]\).
- Ensemble: 24 unique connected labeled rewires generated from a fixed degree-sequence graph using deterministic edge swaps.

The no-interaction negative control sets \(H_E=0\) while leaving the record and recovery operations unchanged.

## Results

| Metric | Result |
|---|---:|
| Graphs | 24 |
| Nodes per graph | 6 |
| Degree sequence | [3,3,2,2,2,2] |
| Edges per graph | 7 |
| Coupling per edge | 1/7 |
| Ensemble mean visibility | 0.917945 |
| SD across graph means | 0.000772 |
| Minimum graph mean | 0.916791 |
| Maximum graph mean | 0.918799 |
| Mean of placement-specific time minima | 0.767658 |
| Mean across-placements SD | 0.028437 |
| Mean optimal local-recovery bound | 0.963760 |
| No-interaction control mean | 1.000000 |
| No-interaction control minimum | 1.000000 |

## Structural descriptors

Across this small rewired ensemble, average clustering took four discrete values and algebraic connectivity took three. Exploratory correlations with graph-mean visibility were:
- clustering vs mean visibility: \(r=-0.9405\);
- algebraic connectivity vs mean visibility: \(r=+0.7508\).

These correlations must not be interpreted as general laws. The 24 labeled graphs collapse into only four graph-isomorphism classes for the tested degree sequence; the correlations are therefore driven by a small number of distinct structures, not 24 independent topologies.

## Findings

1. With the degree sequence, edge count, and total coupling held fixed, rewiring changes local recovery, but the graph-averaged effect is small in this six-node ensemble.
2. Placement and time-dependent worst-case behavior vary more visibly than the graph-mean visibility.
3. The no-interaction control gives exactly 1.0 recovery at every time and placement, confirming that the degradation in the main model comes from environment evolution rather than the record/recovery operations alone.
4. The root-fidelity bound remains above the fixed-recovery visibility in every tested graph and placement.

## Limits

Small closed noiseless system; exact unitary evolution; one degree sequence; one coupling allocation rule; 24 labeled rewires but only four non-isomorphic graph classes; 41-point time sampling. The result does not establish a universal topology law. The correlation analysis is exploratory and underpowered.

## Conclusion

When local degree sequence and total interaction budget are controlled, graph rewiring still changes the recovery profile, but the ensemble-mean differences are small. The stronger observed variation is in time minima and initial record placement. A larger study should sample multiple degree sequences and use graph-isomorphism-aware replication.

## Next experiment

V17 should use several distinct degree sequences, include graph-isomorphism-class balancing, test more time resolutions, and preregister one primary outcome. A robustness check should vary the total coupling budget and initial record angle.
