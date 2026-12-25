#!/usr/bin/env python3
"""Ω-PHYSICS v19: thermal diversity vs relational structure and perturbation response.

Closed six-spin Heisenberg environment. No external thermal bath is present.
Requires numpy, scipy, networkx.
Units: k_B=1; total edge coupling=1; local quench amplitude=0.35.
"""
import numpy as np
import networkx as nx
from scipy.linalg import eigh

N=6
TEMPS=[0.0,0.1,0.5,2.0,10.0]
QUENCH_TIME=np.pi/3
QUENCH_AMPLITUDE=0.35
I2=np.eye(2,dtype=complex)
X=np.array([[0,1],[1,0]],complex)
Y=np.array([[0,-1j],[1j,0]],complex)
Z=np.diag([1,-1]).astype(complex)

def site_op(op,site):
    factors=[I2]*N
    factors[site]=op
    result=factors[0]
    for factor in factors[1:]:
        result=np.kron(result,factor)
    return result

XS=[site_op(X,i) for i in range(N)]
YS=[site_op(Y,i) for i in range(N)]
ZS=[site_op(Z,i) for i in range(N)]

def partial_trace(rho,keep):
    traced=[i for i in range(N) if i not in keep]
    order=list(keep)+traced
    tensor=rho.reshape([2]*(2*N)).transpose(order+[i+N for i in order])
    dk,dt=2**len(keep),2**len(traced)
    return np.einsum("aibi->ab",tensor.reshape(dk,dt,dk,dt))

def entropy(rho):
    vals=np.linalg.eigvalsh((rho+rho.conj().T)/2)
    vals=vals[vals>1e-14]
    return float(-np.sum(vals*np.log(vals)))

def gibbs_state(H,T):
    vals,vecs=eigh(H)
    if T==0:
        ground=np.isclose(vals,vals.min(),atol=1e-9)
        basis=vecs[:,ground]
        return basis@basis.conj().T/basis.shape[1]
    weights=np.exp(-(vals-vals.min())/T)
    weights/=weights.sum()
    return (vecs*weights)@vecs.conj().T

def trace_distance(a,b):
    delta=(a-b+a.conj().T-b.conj().T)/2
    return float(np.sum(np.abs(np.linalg.eigvalsh(delta)))/2)

def graph_classes():
    target=[2,2,2,2,3,3]
    result=[]
    for graph in nx.graph_atlas_g():
        if len(graph)==N and nx.is_connected(graph) and sorted(dict(graph.degree()).values())==target:
            result.append(nx.convert_node_labels_to_integers(graph))
    return result

def hamiltonian(graph):
    edges=list(graph.edges())
    H=np.zeros((2**N,2**N),dtype=complex)
    for i,j in edges:
        H+=(XS[i]@XS[j]+YS[i]@YS[j]+ZS[i]@ZS[j])/(4*len(edges))
    return H

def analyze(graph_id,graph,T):
    H=hamiltonian(graph)
    rho=gibbs_state(H,T)
    S=entropy(rho)
    effective_states=float(np.exp(S))
    local_entropies=[entropy(partial_trace(rho,[i])) for i in range(N)]
    total_correlation=float(sum(local_entropies)-S)
    pair_mi=[]
    for i in range(N):
        for j in range(i+1,N):
            mi=(entropy(partial_trace(rho,[i]))+
                entropy(partial_trace(rho,[j]))-
                entropy(partial_trace(rho,[i,j])))
            pair_mi.append(max(0.0,float(mi)))
    pair_count=sum(x>1e-3 for x in pair_mi)
    mean_pair_mi=float(np.mean(pair_mi))
    Hq=H+QUENCH_AMPLITUDE*ZS[0]
    evals,evecs=eigh(Hq)
    U=(evecs*np.exp(-1j*evals*QUENCH_TIME))@evecs.conj().T
    evolved=U@rho@U.conj().T
    response=trace_distance(rho,evolved)
    return dict(graph=graph_id,T=T,S=S,effective_states=effective_states,
                total_correlation=total_correlation,mean_pair_MI=mean_pair_mi,
                correlated_pairs_gt_1e3=pair_count,quench_response=response)

def main():
    graphs=graph_classes()
    print("graphs",len(graphs),"degree_sequence",[2,2,2,2,3,3])
    records=[analyze(gid,g,T) for gid,g in enumerate(graphs) for T in TEMPS]
    print("T,entropy,effective_states,total_correlation,mean_pair_MI,pairs_gt_1e-3,quench_trace_distance")
    for T in TEMPS:
        group=[r for r in records if r["T"]==T]
        keys=["S","effective_states","total_correlation","mean_pair_MI",
              "correlated_pairs_gt_1e3","quench_response"]
        vals=[np.mean([r[k] for r in group]) for k in keys]
        print(",".join([f"{T:g}"]+[f"{v:.6f}" for v in vals]))
    # At infinite-temperature limit rho=I/64, unitary quench leaves it invariant.
    rho_inf=np.eye(2**N,dtype=complex)/(2**N)
    Hq=hamiltonian(graphs[0])+QUENCH_AMPLITUDE*ZS[0]
    ev,V=eigh(Hq); U=(V*np.exp(-1j*ev*QUENCH_TIME))@V.conj().T
    print("infinite_temperature_control_trace_distance",
          f"{trace_distance(rho_inf,U@rho_inf@U.conj().T):.12f}")
    print("CAUTION: this is a closed-system Gibbs-state scan, not bath dynamics.")
    print("Pair mutual information and global total correlation are distinct measures.")

if __name__=="__main__":
    main()
