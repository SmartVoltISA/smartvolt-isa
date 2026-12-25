# Ω-PHYSICS v7 — Partial distinguishability and gradual recovery

**Status:** idealized quantum model; analytic prediction independently checked against numerical state-vector partial traces.

## Question

Does an environmental record have to be perfectly distinguishable to suppress system coherence, or can partially distinguishable records produce a continuous effect?

## Model

A system qubit starts in \(|+\rangle=(|0\rangle+|1\rangle)/\sqrt2\). Each of \(N\) environment qubits starts in \(|0\rangle\). A controlled rotation correlates the system and environment:

- if \(S=0\), the environment remains \(|e_0\rangle=|0\rangle\);
- if \(S=1\), it becomes \(|e_1\rangle=\cos(\theta/2)|0\rangle+\sin(\theta/2)|1\rangle\).

The overlap of the two possible records is

\[
\gamma=\langle e_0|e_1\rangle=\cos(\theta/2).
\]

For independent identical environment qubits, the joint state is

\[
|\Psi\rangle=\frac{|0\rangle|e_0\rangle^{\otimes N}
+|1\rangle|e_1\rangle^{\otimes N}}{\sqrt2}.
\]

Now reverse the controlled interaction on \(k\) accessible environment qubits, erasing those records. The remaining \(N-k\) records have overlap \(\gamma^{N-k}\). Therefore

\[
V=2|\rho_{01}|=|\gamma|^{N-k}
=|\cos(\theta/2)|^{N-k},
\]

and the system purity is

\[
\mathrm{Tr}(\rho_S^2)=\frac{1+V^2}{2}.
\]

## Numerical check

The accompanying NumPy script explicitly constructs the conditional environment branch vectors, forms the reduced system density matrix by partial trace, and checks the numerical visibility and purity against the analytic formulas for \(N=4\), five angles, and every \(k=0,1,2,3,4\). It also checks the limiting controls.

Selected results for \(N=4\), \(\theta=\pi/2\):

| Reversed records k | Remaining records | Visibility V | System purity |
|---:|---:|---:|---:|
| 0 | 4 | 0.250000 | 0.531250 |
| 1 | 3 | 0.353553 | 0.562500 |
| 2 | 2 | 0.500000 | 0.625000 |
| 3 | 1 | 0.707107 | 0.750000 |
| 4 | 0 | 1.000000 | 1.000000 |

## Boundary controls

- \(\theta=0\): the two records are identical; the environment stores no which-branch information, and visibility remains 1.
- \(\theta=\pi\): the records are orthogonal; any unreversed record makes visibility zero. This recovers the sharp limiting behavior of v6.
- \(k=N\): all records are uncomputed; coherence returns to 1 in this ideal reversible model.

## Result

Partial distinguishability gives a smooth recovery law. The v6 all-or-nothing result is a boundary case, not the generic behavior of this model.

The environment's influence is governed jointly by (1) the number of records left behind and (2) how distinguishable each record is. The record overlap composes multiplicatively for independent environment elements.

## Limits and interpretation

This is a finite, noiseless, pure-state model with identical independent environment qubits and exact controlled operations. It does not establish a new physical law, does not model a realistic thermal bath, and does not by itself explain irreversible decoherence. Reversing a controlled interaction is an idealized information-erasure operation requiring coherent access to the relevant degrees of freedom.

The result supports a precise statement within the model: environmental records suppress coherence in proportion to their distinguishability, and partial access permits graded recovery.

## Next test

V8 should introduce a specified environment noise channel and calculate its effect without assuming the answer. Candidate channels should be tested separately, with controls verifying that the chosen noise actually changes the record overlap or the recovery operation.
