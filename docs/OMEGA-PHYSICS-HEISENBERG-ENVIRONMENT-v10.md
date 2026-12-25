# Ω-PHYSICS v10 — Heisenberg-coupled environment and history reversal

**Status:** finite-dimensional numerical experiment; NumPy simulation with exact matrix exponentiation via Hermitian eigendecomposition.

## Question

Can an environment's internal physical interaction redistribute a record, and can the system recover its coherence when the interaction history is known accurately enough to reverse?

## Model

Three qubits are used:

- System S starts in \(|+\rangle=(|0\rangle+|1\rangle)/\sqrt2\).
- Environment qubits E1 and E2 start in \(|00\rangle\).
- A controlled rotation \(CR_y(\theta)\), with \(\theta=\pi/2\), correlates S with E1.
- E1 and E2 interact under the isotropic Heisenberg Hamiltonian

\[
H_E=\frac{J}{4}(X_1X_2+Y_1Y_2+Z_1Z_2).
\]

The environment evolves for duration \(t\), then a recovery operation is attempted. The recovery applies the inverse environment evolution computed with an estimated coupling \(J_{est}\), followed by \(CR_y(-\theta)\) to erase the original record.

We measure system visibility \(V=2|\rho_{01}|\) and purity \(P=\mathrm{Tr}(\rho_S^2)\).

## Numerical results

For \(J=1\), \(\theta=\pi/2\):

| Interaction duration t | No history reversal: V | Exact history reversal: V |
|---:|---:|---:|
| 0 | 1.000000 | 1.000000 |
| π/8 | 0.985624 | 1.000000 |
| π/4 | 0.943485 | 1.000000 |
| π/2 | 0.790569 | 1.000000 |
| π | 0.500000 | 1.000000 |

At \(t=\pi/2\), parameter mismatch gives:

| Estimated coupling / true coupling | Visibility | Purity |
|---:|---:|---:|
| 1.00 | 1.000000 | 1.000000 |
| 0.90 | 0.997689 | 0.997692 |
| 0.75 | 0.985624 | 0.985727 |
| 0.50 | 0.943485 | 0.945082 |
| 0.00 | 0.790569 | 0.812500 |

## Interpretation

1. The Heisenberg interaction redistributes the environment record. If we do not reverse that evolution, the subsequent attempt to erase the original E1 record is imperfect.
2. If the full environment interaction is known and can be reversed on both E1 and E2, the initial record is restored and then erased; visibility returns to 1 in this ideal model.
3. A coupling-model error leaves residual correlations and incomplete recovery. The tested mismatch values show a monotonic reduction in recovery quality for this parameter slice.

## Critical access limitation

The exact inverse \(e^{+iH_Et}\) acts jointly on E1 and E2. It requires coherent control of both environment qubits. Access to E1 alone is not sufficient to reverse a general entangling E1–E2 interaction. Thus the full-reversal result must not be misreported as recovery from partial access.

This is a central physical distinction: knowing the Hamiltonian is not the same as having operational access to all degrees of freedom on which it acts.

## Controls and limits

- Zero duration is a null control.
- Exact inverse with the true coupling recovers visibility to numerical precision.
- Incorrect coupling produces residual loss.
- The environment is only two qubits, isolated, and noiseless; the model is not a thermal bath and does not demonstrate fundamental reversibility of macroscopic decoherence.
- The numerical result is specific to the chosen initial state, isotropic Heisenberg coupling, and recovery protocol.

## Ω interpretation

Within this model, memory is not a static payload. The environment's internal relations redistribute the record. Recoverability depends on the history model, parameter accuracy, and access to the degrees of freedom participating in the interaction.

The experiment supports a precise engineering analogy for Ω/SPACE memory architecture: a stored trace, its evolving relational context, and the ability to reconstruct the transformation history are distinct capabilities. This analogy is not a claim that quantum memory and software memory are physically identical.

## Next experiment

V11 should explicitly enforce partial access: only E1 can be acted upon while E2 remains inaccessible. Compare local recovery strategies against the full-access benchmark, and quantify the irreducible loss caused by inaccessible environmental correlations.
