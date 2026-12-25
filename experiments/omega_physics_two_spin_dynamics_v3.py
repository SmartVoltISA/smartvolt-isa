"""Ω-PHYSICS v3: time evolution of two spin-1/2 particles.
Requires Python 3 and NumPy. Uses hbar=1 and J=1.
"""
import csv
import numpy as np

up=np.array([1,0],complex)
down=np.array([0,1],complex)
psi0=np.kron(up,down)
sx=np.array([[0,1],[1,0]],complex)
sy=np.array([[0,-1j],[1j,0]],complex)
sz=np.array([[1,0],[0,-1]],complex)
paulis=[sx,sy,sz]
I=np.eye(2,dtype=complex)

def ptrace_a(rho):
    t=rho.reshape(2,2,2,2)
    return np.einsum('ijkj->ik',t)

def ptrace_b(rho):
    t=rho.reshape(2,2,2,2)
    return np.einsum('ijil->jl',t)

def purity(rho):
    return float(np.trace(rho@rho).real)

def concurrence(psi):
    a,b,c,d=psi
    return float(2*abs(a*d-b*c))

def make_h(J):
    return J/4*(np.kron(sx,sx)+np.kron(sy,sy)+np.kron(sz,sz))

def evolve(psi0,H,t):
    e,v=np.linalg.eigh(H)
    return v @ (np.exp(-1j*e*t)*(v.conj().T@psi0))

def measure(J,t):
    H=make_h(J)
    psi=evolve(psi0,H,t)
    rho=np.outer(psi,psi.conj())
    ra,rb=ptrace_a(rho),ptrace_b(rho)
    corr=[[float(np.vdot(psi,np.kron(a,b)@psi).real) for b in paulis] for a in paulis]
    return {
        "J":J,"t":t,"global_purity":purity(rho),
        "local_purity_A":purity(ra),"local_purity_B":purity(rb),
        "concurrence":concurrence(psi),
        **{f"C_{i}{j}":corr[i][j] for i in range(3) for j in range(3)}
    }

def main():
    times=[0,np.pi/4,np.pi/2,3*np.pi/4,np.pi]
    rows=[]
    for J in (1.0,0.0):
        for t in times:
            rows.append(measure(J,t))
    with open("omega_physics_two_spin_dynamics_v3.csv","w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    for r in rows:
        print("J={J:.1f} t={t:.6f} purity(local)={local_purity_A:.6f} concurrence={concurrence:.6f}".format(**r))
        print("  C =")
        print(np.array([[r[f"C_{i}{j}"] for j in range(3)] for i in range(3)]).round(4))
    print("Saved omega_physics_two_spin_dynamics_v3.csv")

if __name__=="__main__": main()
