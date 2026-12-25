# Ω-PHYSICS v12 — Graph topology and local recovery

**Status:** numerical finite-dimensional quantum simulation; dense parameter sweep and consistency checks specified in the accompanying script.

## Question

How does the topology of an interacting environment affect the spread of a record initially written into one accessible node, and how much can be recovered by acting on that node alone?

## Model

The system qubit S starts in \(|+\rangle\). Environment nodes start in \(|00\rangle\) or \(|000\rangle\). A controlled rotation writes a record only into E1, with \(\theta=\pi/2\). The environment evolves under an isotropic Heisenberg interaction on graph edges:

\[
H_E=\sum_{(i,j)\in E}\frac{J}{4}
(X_iX_j+Y_iY_j+Z_iZ_j),\qquad \hbar=1,\quad J=1.
\]

Only E1 is accessible for recovery. We apply the fixed inverse of the original record-writing operation on E1, conditioned on S=1. All other environment nodes are inaccessible.

Three graphs are compared:
- **edge2:** two nodes, one edge (E1-E2);
- **chain3:** three nodes, E1-E2-E3;
- **triangle3:** three nodes, all three pairwise edges.

Metrics:
- fixed E1-only recovery visibility \(V=2|\rho_{01}|\);
- optimal local-recovery upper bound, given by root fidelity between the two conditional reduced states of the inaccessible nodes;
- no-recovery visibility, equal to the overlap of the complete conditional environment states.

## Results

For selected times:

| Graph | t | Fixed E1 recovery | Optimal E1 bound | No recovery |
|---|---:|---:|---:|---:|
| edge2 | 0 | 1.000000 | 1.000000 | 0.707107 |
| edge2 | π/4 | 0.943486 | 0.962692 | 0.707107 |
| edge2 | π/2 | 0.790569 | 0.866025 | 0.707107 |
| edge2 | π | 0.500000 | 0.707107 | 0.707107 |
| chain3 | 0 | 1.000000 | 1.000000 | 0.707107 |
| chain3 | π/4 | 0.945427 | 0.963644 | 0.707107 |
| chain3 | π/2 | 0.819160 | 0.879211 | 0.707107 |
| chain3 | π | 0.687184 | 0.781736 | 0.707107 |
| chain3 | 2π | 0.333333 | 0.745356 | 0.707107 |
| triangle3 | 0 | 1.000000 | 1.000000 | 0.707107 |
| triangle3 | π/4 | 0.851843 | 0.928880 | 0.707107 |
| triangle3 | π/2 | 0.491209 | 0.787809 | 0.707107 |
| triangle3 | π | 0.745356 | 0.881917 | 0.707107 |
| triangle3 | 2π | 0.333333 | 0.745356 | 0.707107 |

The script checks 101 time points over \([0,2\pi]\) for each topology, verifies the initial perfect-recovery control, confirms invariant full-environment overlap, and asserts that fixed recovery never exceeds the optimal bound.

## Interpretation

1. The complete conditional environment overlap is invariant under the common environment unitary. Thus the no-recovery visibility remains \(1/\sqrt2\).
2. The local recovery response depends on topology and time; it is not a monotonic function of time.
3. The triangle spreads the record more strongly than the chain at \(t=\pi/2\) in this parameterization, but at later times the ordering changes. Graph connectivity alone does not define a universal monotonic ranking.
4. The three-node chain and triangle show nontrivial recurrences and interference. A single snapshot cannot characterize information spreading.
5. The optimal E1-only bound is set by the distinguishability of the inaccessible remainder, not simply by the number of edges.

## Limits

This is a closed, noiseless, small-spin model with identical isotropic couplings and exact coherent control. Graphs have different edge counts and node counts, so comparisons are not normalized by total interaction energy. Results are model-specific and do not establish a universal graph law or new physical principle.

## Next experiment

V13 should separate topology from total interaction strength: normalize total coupling per graph, vary edge weights, and compare time-averaged recovery and recurrence measures over multiple initial record placements.
