"""Ω-PHYSICS v4: history and order effects in two-qubit interactions.
Requires Python 3 and NumPy. Units: hbar=1.
"""
import numpy as np
from math import pi

sx=np.array([[0,1],[1,0]],complex)
sy=np.array([[0,-1j],[1j,0]],complex)
sz=np.array([[1,0],[0,-1]],complex)
up=np.array([1,0],complex); down=np.array([0,1],complex)
psi0=np.kron(up,down)

def evolve(psi,H,dt):
    e,v=np.linalg.eigh(H)
    return v @ (np.exp(-1j*e*dt)*(v.conj().T@psi))

def concurrence(psi):
    a,b,c,d=psi
    return float(2*abs(a*d-b*c))

def reduced_A(psi):
    rho=np.outer(psi,psi.conj()).reshape(2,2,2,2)
    return np.einsum('ijkj->ik',rho)

def purity(rho):
    return float(np.trace(rho@rho).real)

def run_profile(profile,H0):
    psi=psi0.copy()
    for J,dt in profile:
        psi=evolve(psi,J*H0,dt)
    return psi

H_iso=(np.kron(sx,sx)+np.kron(sy,sy)+np.kron(sz,sz))/4
profiles={
 "constant":[(1.0,pi/2)],
 "pulse_then_off":[(2.0,pi/4),(0.0,pi/4)],
 "off_then_pulse":[(0.0,pi/4),(2.0,pi/4)],
}
print("A) Same interaction structure; equal integral J dt = pi/2")
states={}
for name,p in profiles.items():
    states[name]=run_profile(p,H_iso)
    print(name,"concurrence",round(concurrence(states[name]),8))
for a,b in [("constant","pulse_then_off"),("constant","off_then_pulse")]:
    fidelity=abs(np.vdot(states[a],states[b]))**2
    print("fidelity",a,b,round(float(fidelity),10))

# Noncommuting two-body interaction channels
H1=np.kron(sx,sx)/4
H2=np.kron(sx,sz)/4
comm_norm=float(np.linalg.norm(H1@H2-H2@H1))
AB=evolve(evolve(psi0,H1,pi),H2,pi)
BA=evolve(evolve(psi0,H2,pi),H1,pi)
print("\nB) Reverse order of noncommuting interactions")
print("commutator norm",round(comm_norm,8))
for name,psi in [("AB",AB),("BA",BA)]:
    print(name,"concurrence",round(concurrence(psi),8),
          "local_A_purity",round(purity(reduced_A(psi)),8))
print("state_vector_distance",round(float(np.linalg.norm(AB-BA)),8))
print("fidelity_AB_BA",round(float(abs(np.vdot(AB,BA))**2),8))
