# Ω-PHYSICS v8 — Environment change, partial access, and recovery error

**Status:** finite-dimensional density-matrix simulation; numerical results checked against analytic controls for the selected channels.

## Question

How does the system recover when the environment changes after recording information? We separate three effects that must not be conflated:

1. noise acting on environmental records;
2. inability to access every environmental degree of freedom;
3. error in the operation intended to erase an accessible record.

## Base model

One system qubit starts in \(|+\rangle\). Each of \(N\) environment qubits starts in \(|0\rangle\). A controlled rotation writes a record:

\[
|0\rangle_S|0\rangle_E\mapsto |0\rangle_S|0\rangle_E,
\qquad
|1\rangle_S|0\rangle_E\mapsto
|1\rangle_S(\cos(\theta/2)|0\rangle+\sin(\theta/2)|1\rangle).
\]

The record overlap is \(\gamma=\cos(\theta/2)\). With no noise and exact reversal on \(k\) of \(N\) records,

\[
V=|\gamma|^{N-k},\qquad
\mathrm{Tr}(\rho_S^2)=\frac{1+V^2}{2}.
\]

## Experiment A — noise in the environment

After writing the records, apply one of two independent single-qubit channels to every environment qubit:

- Bit flip: \(\mathcal E(\rho)=(1-p)\rho+pX\rho X\).
- Depolarizing: \(\mathcal E(\rho)=(1-p)\rho+\frac p3(X\rho X+Y\rho Y+Z\rho Z)\).

Then apply exact inverse interactions to all accessible records. For \(N=2\), \(\theta=\pi/2\), and full access, numerical visibility is:

| Environment channel | p=0 | p=0.05 | p=0.20 |
|---|---:|---:|---:|
| Bit flip | 1.000000 | 0.902500 | 0.640000 |
| Depolarizing | 1.000000 | 0.934444 | 0.751111 |

For these settings, the observed factors are \((1-p)^N\) for bit flip and \((1-2p/3)^N\) for depolarizing noise. These are channel- and encoding-specific results, not universal laws.

## Experiment B — partial access

For \(N=2\), \(\theta=\pi/2\), clean environment:

| Reversed records k | Visibility |
|---:|---:|
| 0 | 0.500000 |
| 1 | 0.707107 |
| 2 | 1.000000 |

With bit-flip noise \(p=0.05\) on both environment qubits, the corresponding visibilities are 0.500000, 0.671751, and 0.902500. The inaccessible record limits recovery; noise on a record that is never uncomputed does not simply behave like noise on a recovered record.

## Experiment C — imperfect recovery operation

Model the inverse operation as a controlled rotation by \(-\theta+\delta\), where \(\delta\) is the angle error. With \(N=2\), \(\theta=\pi/2\), full access and no environmental noise:

| Angle error δ (radians) | Visibility |
|---:|---:|
| 0.0 | 1.000000 |
| 0.1 | 0.997502 |
| 0.3 | 0.977668 |

In this setting the residual overlap is \(|\cos(\delta/2)|^N\).

## Interpretation

The environment is not a single undifferentiated memory. Its effect depends on the state of each record, how that record changes, whether it remains accessible, and how accurately the inverse operation is performed. In this model, environmental noise and recovery error reduce the restored coherence even when all records are nominally accessible.

The key distinction is between:
- **record persistence:** information remains encoded in degrees of freedom not reversed;
- **record corruption:** a channel changes the encoded record;
- **recovery imperfection:** the attempted erasure leaves residual correlation.

These mechanisms can produce similar reductions in visibility but are not interchangeable. They must be independently controlled in experiments.

## Limits

This is an ideal finite register with pure initial states and explicitly chosen noise channels. It is not a thermal bath, does not model spatial propagation or continuous time, and does not establish a new physical law. The results depend on the selected controlled-rotation encoding and channel definitions. No inference about real-world irreversibility follows from this closed finite model alone.

## Next test

V9 should make the environment evolve between recording and recovery under a specified interaction that does not commute with the record-writing operation. Compare (i) reversible known evolution, (ii) unknown/unobserved evolution, and (iii) a control with no environmental evolution. This tests whether the *history and order* of environmental transformations determine recoverability.
