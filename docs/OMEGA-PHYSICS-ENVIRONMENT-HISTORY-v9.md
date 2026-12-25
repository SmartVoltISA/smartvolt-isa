# Ω-PHYSICS v9 — Environment history and partial recovery

**Status:** finite three-qubit simulation; deterministic numerical experiment with explicit controls.

## Research question

When the environment evolves internally after recording information about a system, can partial recovery still work? Does knowing and reversing the environment's history change the result?

## Model

Three qubits are used: system \(S\), environment elements \(E_1,E_2\).

1. The system starts in \(|+\rangle=(|0\rangle+|1\rangle)/\sqrt2\).
2. Both environment qubits start in \(|0\rangle\).
3. Controlled rotations \(CR_y(\pi/2)\) correlate each environment qubit with the system branch.
4. The two environment qubits undergo a common two-qubit unitary \(U_E\).
5. Only \(E_1\) is accessible for record erasure. The controlled inverse rotation is applied to \(E_1\), then the environment is traced out.

Three conditions are compared:
- no internal environment evolution: \(U_E=I\);
- an unknown, deterministic generic unitary \(U_E\), not reversed;
- the same known unitary followed by its exact inverse \(U_E^\dagger\), before partial record erasure.

The generic unitary is generated reproducibly from a seeded complex Gaussian matrix by QR decomposition.

## Results

| Condition | System visibility | System purity |
|---|---:|---:|
| No environment evolution | 0.707107 | 0.750000 |
| Unknown internal unitary | 0.264892 | 0.535084 |
| Known unitary, history reversed | 0.707107 | 0.750000 |

Visibility is \(V=2|\rho_{01}|\), and purity is \(\mathrm{Tr}(\rho_S^2)\).

The unknown internal transformation redistributes branch information across the two environment qubits. With access only to \(E_1\), the same local uncomputation no longer restores as much coherence. When the exact history is known and reversed, the baseline partial-access result returns.

## Critical invariant

A common unitary applied to the entire environment preserves the inner product of the two full conditional environment states:

\[
\langle E_0|U_E^\dagger U_E|E_1\rangle
=\langle E_0|E_1\rangle.
\]

Therefore this experiment does **not** show that the environment's global record or total decoherence has increased. It shows that internal evolution can redistribute where the record is stored, changing what can be recovered from a restricted subsystem.

## Interpretation

Within this model, history matters operationally when access is limited. Knowing the transformation allows us to reverse the redistribution before attempting local recovery. Without that knowledge, the same recovery operation can be ineffective.

This is standard unitary quantum mechanics in a small simulated system, not a new physical law and not a realistic model of a macroscopic bath.

## Limitations

- Only three qubits are simulated.
- The internal unitary is a reproducible generic mathematical unitary, not a calibrated interaction Hamiltonian for a specific material.
- The “unknown” case means the correction is not applied; it does not imply that information is destroyed.
- The model assumes coherent control and exact gates in the corrected case.
- It does not include measurement, thermalization, or irreversible coupling to external degrees of freedom.

## Next test

V10 should replace the generic unitary with a parameterized physical interaction, such as an exchange coupling between environment spins, then test partial access, imperfect knowledge of the coupling, and finite-time reversal error. Compare full-environment invariants with locally accessible recovery.
