"""Ω-PHYSICS v6: environment size, partial recovery and phase noise.
Analytic toy model for one system qubit and N environmental qubits.
"""
import numpy as np

def visibility(N, p):
    # Each environment qubit independently receives Z with probability p.
    return abs(1.0 - 2.0*p)**N

def system_purity(V):
    # rho_S has diagonal entries 1/2 and off-diagonal magnitude V/2.
    return (1.0 + V*V)/2.0

def partial_recovery_visibility(N, recovered, p):
    # With orthogonal which-path records |0> and |1>, any unrecovered
    # environment qubit keeps the system coherence at zero after tracing E.
    if recovered < N:
        return 0.0
    return visibility(N,p)

def main():
    print("FULL RECOVERY: coherence visibility V")
    ps=(0.0,0.01,0.05,0.10,0.25)
    print("N,p,"+",".join(str(p) for p in ps))
    for n in (1,2,4,8):
        vals=[visibility(n,p) for p in ps]
        print(n,*(f"{v:.6f}" for v in vals),sep=",")

    print("\nPURITY after full recovery")
    for n in (1,2,4,8):
        for p in (0.0,0.05,0.10,0.25):
            v=visibility(n,p)
            print(f"N={n}, p={p:.2f}, V={v:.6f}, purity={system_purity(v):.6f}")

    print("\nPARTIAL RECOVERY at p=0.05")
    for n in (1,2,4,8):
        for k in (0,n//2,n):
            v=partial_recovery_visibility(n,k,0.05)
            print(f"N={n}, recovered={k}, V={v:.6f}")

    # Sanity checks: ideal complete reversal; no coherence if one record remains.
    assert partial_recovery_visibility(4,4,0.0)==1.0
    assert partial_recovery_visibility(4,3,0.0)==0.0
    assert abs(visibility(4,0.05)-0.6561)<1e-12
    print("\nPASS: analytic checks")

if __name__=="__main__":
    main()
