"""Ω-PHYSICS v2: three two-qubit states with identical local marginals.
Requires Python 3 and NumPy.
"""
import numpy as np

up=np.array([1,0],dtype=complex)
down=np.array([0,1],dtype=complex)
u_d=np.kron(up,down)
d_u=np.kron(down,up)

def projector(psi):
    return np.outer(psi,psi.conj())

def partial_trace_A(rho):
    t=rho.reshape(2,2,2,2)
    return np.einsum('ijkj->ik',t)

def partial_trace_B(rho):
    t=rho.reshape(2,2,2,2)
    return np.einsum('ijil->jl',t)

def purity(rho):
    return float(np.trace(rho@rho).real)

def entropy_bits(rho):
    vals=np.linalg.eigvalsh(rho)
    vals=vals[vals>1e-12]
    return float(-np.sum(vals*np.log2(vals)))

sx=np.array([[0,1],[1,0]],complex)
sy=np.array([[0,-1j],[1j,0]],complex)
sz=np.array([[1,0],[0,-1]],complex)
observables={"xx":np.kron(sx,sx),"yy":np.kron(sy,sy),"zz":np.kron(sz,sz)}

singlet=(u_d-d_u)/np.sqrt(2)
triplet=(u_d+d_u)/np.sqrt(2)
states={
 "singlet":projector(singlet),
 "bell_triplet":projector(triplet),
 "classical_mixture":0.5*projector(u_d)+0.5*projector(d_u),
}

reference=np.eye(2,dtype=complex)/2
for name,rho in states.items():
    ra,rb=partial_trace_A(rho),partial_trace_B(rho)
    assert np.allclose(ra,reference) and np.allclose(rb,reference)
    corr={k:float(np.trace(rho@op).real) for k,op in observables.items()}
    print("\n",name)
    print("rho_A =\n",np.round(ra,4))
    print("rho_B =\n",np.round(rb,4))
    print("global purity:",round(purity(rho),6))
    print("local purity A/B:",round(purity(ra),6),round(purity(rb),6))
    print("global entropy bits:",round(entropy_bits(rho),6))
    print("correlations:",{k:round(v,6) for k,v in corr.items()})

print("\nPASS: all three states have identical maximally mixed local marginals.")
