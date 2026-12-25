# Ω-PHYSICS v11 — Local recovery with inaccessible environment fragment

**Status:** finite idealized quantum model; numerical results checked against the analytic structure of the two-qubit Heisenberg interaction.

## Question

Can the system be recovered by acting only on E1 after the record has spread through an interacting environment E1-E2, while E2 remains inaccessible?

## Model

Qubit order is S, E1, E2. The system starts in \(|+\rangle\), while the environment starts in \(|00\rangle\). A controlled \(R_y(\theta)\) writes a record only into E1:

\[
|0\rangle_S|00\rangle_E\mapsto |0\rangle_S|00\rangle_E,
\quad
|1\rangle_S|00\rangle_E\mapsto
|1\rangle_S(\cos(\theta/2)|0\rangle+\sin(\theta/2)|1\rangle)_{E1}|0\rangle_{E2}.
\]

The environment then evolves under

\[
H_E=\frac{J}{4}(X_1X_2+Y_1Y_2+Z_1Z_2),\qquad \hbar=1.
\]

After duration \(t\), only E1 is accessible. We apply the inverse of the original record-writing rotation to E1, conditioned on S=1. E2 is untouched.

## Results

For \(\theta=\pi/2\), \(J=1\), the no-recovery visibility remains \(1/\sqrt2\) at all times. This is expected: a common unitary on the full environment preserves the overlap of the two complete conditional environment states.

The fixed E1-only recovery changes with interaction duration:

| t | No recovery | Fixed E1-only recovery | Optimal E1-only bound |
|---:|---:|---:|---:|
| 0 | 0.707107 | 1.000000 | 1.000000 |
| π/8 | 0.707107 | 0.985624 | 0.990439 |
| π/4 | 0.707107 | 0.943486 | 0.962692 |
| 3π/8 | 0.707107 | 0.876645 | 0.919604 |
| π/2 | 0.707107 | 0.790569 | 0.866025 |
| 5π/8 | 0.707107 | 0.693897 | 0.808906 |
| 3π/4 | 0.707107 | 0.599862 | 0.757115 |
| 7π/8 | 0.707107 | 0.527774 | 0.720437 |
| π | 0.707107 | 0.500000 | 0.707107 |

The optimal local-recovery bound is the root fidelity between the two conditional reduced states of inaccessible E2:

\[
V_{\max,E1}=F_{\rm root}(\rho_{E2}^{(0)},\rho_{E2}^{(1)})
=\mathrm{Tr}\sqrt{\sqrt{\rho_0}\rho_1\sqrt{\rho_0}}.
\]

This is the maximum overlap obtainable by a suitable controlled unitary on accessible E1, by Uhlmann's theorem. It is an upper bound for the particular fixed inverse rotation used in the experiment.

## Interpretation

1. The overlap of the complete environment branches is invariant under common environment evolution. Hence the no-recovery visibility is constant.
2. The information initially localized in E1 spreads into E2 through the Heisenberg interaction.
3. As E2 becomes more distinguishable between the two system branches, E1-only recovery becomes less effective.
4. At \(t=0\), E1-only recovery is perfect. At \(t=\pi\), the fixed inverse on E1 recovers visibility 0.5, while even the optimal E1-only operation cannot exceed \(1/\sqrt2\).

## Controls and limits

The script checks the zero-interaction-duration control and the long-duration endpoint. It also checks that fixed recovery does not exceed the fidelity bound.

This is a three-qubit closed, noiseless model with exact unitary control. The optimal bound assumes arbitrary coherent control on E1 conditioned on the system branch; it does not include measurement restrictions, control noise, or energetic cost. It is not evidence for a new physical law.

## Conclusion

Access to a subsystem is not equivalent to access to all information initially stored in it. Internal environment interactions can delocalize the record. The amount recoverable from E1 alone is limited by how distinguishable the inaccessible E2 states have become.

## Next experiment

V12: compare different environment graphs (single edge, chain, triangle) and identify how topology and interaction time control the spread of the record and the local-recovery bound.
