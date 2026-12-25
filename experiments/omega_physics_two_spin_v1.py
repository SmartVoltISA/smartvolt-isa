"""Ω-PHYSICS v1: local subsystems vs relational quantum properties.
Requires Python 3 and NumPy. Reproduces the two-spin-1/2 Heisenberg model.
"""
import numpy as np

up=np.array([1,0],dtype=complex)
down=np.array([0,1],dtype=complex)
I=np.eye(2,dtype=complex)
sx=np.array([[0,1],[1,0]],dtype=complex)
sy=np.array([[0,-1j],[1j,0]],dtype=complex)
sz=np.array([[1,0],[0,-1]],dtype=complex)

def density(psi):
    return np.outer(psi,psi.conj())

def partial_trace(rho, keep):
    t=rho.reshape(2,2,2,2)
    return np.einsum('ijkj->ik',t) if keep==0 else np.einsum('ijil->jl',t)

def purity(rho):
    return float(np.trace(rho@rho).real)

states={
    "product_up_down":np.kron(up,down),
    "singlet":(np.kron(up,down)-np.kron(down,up))/np.sqrt(2),
}
for name,psi in states.items():
    r=density(psi)
    ra,rb=partial_trace(r,0),partial_trace(r,1)
    print("\nSTATE",name)
    print("global purity",purity(r))
    print("A reduced density matrix\n",np.round(ra,4))
    print("B reduced density matrix\n",np.round(rb,4))
    print("local purities",purity(ra),purity(rb))
    for label,op in [("xx",np.kron(sx,sx)),("yy",np.kron(sy,sy)),("zz",np.kron(sz,sz))]:
        print("correlation",label,round(float(np.vdot(psi,op@psi).real),6))

J=1.0
H=J/4*(np.kron(sx,sx)+np.kron(sy,sy)+np.kron(sz,sz))
eigenvalues,eigenvectors=np.linalg.eigh(H)
print("\nHeisenberg Hamiltonian J=1\n",np.round(H,4))
print("eigenvalues",np.round(eigenvalues,6))
print("expected: singlet -3J/4; triplet +J/4 (threefold)")

# Change coupling without changing particle identity or Hilbert-space dimension.
for coupling in (1.0,-1.0,0.0):
    Hc=coupling/4*(np.kron(sx,sx)+np.kron(sy,sy)+np.kron(sz,sz))
    print("J",coupling,"spectrum",np.round(np.linalg.eigvalsh(Hc),6))
