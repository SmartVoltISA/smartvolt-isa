"""Ω-PHYSICS v5: environment memory and recoherence.
Pure NumPy. Idealized collision model, not a realistic thermal bath.
"""
import numpy as np

I=np.eye(2,dtype=complex)
zero=np.array([1,0],complex)
plus=np.array([1,1],complex)/np.sqrt(2)
CNOT=np.array([[1,0,0,0],
               [0,1,0,0],
               [0,0,0,1],
               [0,0,1,0]],complex)

def apply_single(psi,op,target,n):
    ops=[I]*n
    ops[target]=op
    U=ops[0]
    for a in ops[1:]:
        U=np.kron(U,a)
    return U@psi

def controlled_x(n,env_target):
    U=np.zeros((2**n,2**n),complex)
    for idx in range(2**n):
        bits=[(idx>>(n-1-k))&1 for k in range(n)]
        out=bits.copy()
        if bits[0]:
            out[env_target]^=1
        j=0
        for bit in out:
            j=(j<<1)|bit
        U[j,idx]=1
    return U

def reduced_system(psi,dim_system=2):
    matrix=psi.reshape(dim_system,-1)
    return matrix@matrix.conj().T

def purity(rho):
    return float(np.trace(rho@rho).real)

def entropy_bits(rho):
    vals=np.linalg.eigvalsh(rho)
    vals=vals[vals>1e-12]
    return float(-np.sum(vals*np.log2(vals)))

def report(label,rho):
    print(label,
          "purity",round(purity(rho),8),
          "coherence_abs",round(float(abs(rho[0,1])),8),
          "entropy_bits",round(entropy_bits(rho),8))
    print(np.round(rho,6))

# Scenario A: same environmental qubit is encountered twice.
psi=np.kron(plus,zero) # order S,E
psi=CNOT@psi
report("same_environment_after_first",reduced_system(psi))
psi=CNOT@psi
report("same_environment_after_second",reduced_system(psi))

# Scenario B: each collision uses a fresh, independent environmental qubit.
psi_fresh=np.kron(np.kron(plus,zero),zero) # order S,E1,E2
U1=controlled_x(3,1)
U2=controlled_x(3,2)
psi_fresh=U1@psi_fresh
report("fresh_environment_after_first",reduced_system(psi_fresh))
psi_fresh=U2@psi_fresh
report("fresh_environment_after_second",reduced_system(psi_fresh))

print("Expected: same environment restores |+>; fresh environment leaves S maximally mixed.")
