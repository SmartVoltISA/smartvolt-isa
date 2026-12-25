"""Ω-PHYSICS v27: scale, intervention location, topology and coupling normalization.
Exact finite-state continuous-time Glauber dynamics. Requires numpy, scipy, pandas.
"""
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import expm_multiply

def make_edges(n, family):
    if family == "ring":
        return sorted({tuple(sorted((i, (i+1)%n))) for i in range(n)})
    if family == "circulant3":
        e=set()
        for i in range(n):
            e.add(tuple(sorted((i,(i+1)%n))))
            e.add(tuple(sorted((i,(i+n//2)%n))))
        return sorted(e)
    if family == "hub_ring":
        e={(0,i) for i in range(1,n)}
        for i in range(1,n):
            e.add(tuple(sorted((i,1+(i%(n-1))))))
        return sorted(e)
    raise ValueError(family)

def model(n, edges, T, normalization):
    size=1<<n; ids=np.arange(size,dtype=np.uint32)
    s=np.empty((size,n),dtype=np.int8)
    for j in range(n): s[:,j]=2*((ids>>j)&1).astype(np.int8)-1
    J=1/len(edges) if normalization=="fixed_total" else 1.0
    E=np.zeros(size); nb=[[] for _ in range(n)]
    for i,j in edges:
        E-=J*s[:,i]*s[:,j]; nb[i].append(j); nb[j].append(i)
    rr=[]; cc=[]; vv=[]
    for i in range(n):
        h=np.zeros(size)
        for j in nb[i]: h+=s[:,j]
        rate=1/(1+np.exp(np.clip((2*J*s[:,i]*h)/T,-700,700)))
        rr.append((ids^(1<<i)).astype(np.int64)); cc.append(ids.astype(np.int64)); vv.append(rate)
    rr=np.concatenate(rr); cc=np.concatenate(cc); vv=np.concatenate(vv)
    diag=np.zeros(size); np.add.at(diag,cc,-vv)
    rr=np.concatenate([rr,ids.astype(np.int64)]); cc=np.concatenate([cc,ids.astype(np.int64)]); vv=np.concatenate([vv,diag])
    return s,E,csr_matrix((vv,(rr,cc)),shape=(size,size))

def pair(s,E,node,T):
    size,n=s.shape; ids=np.arange(size,dtype=np.uint32)
    w=np.exp(-(E-E.min())/T); eq=w/w.sum()
    key=(ids&((1<<node)-1))|((ids>>(node+1))<<node)
    marginal=np.bincount(key,weights=eq); bit=((ids>>node)&1).astype(bool)
    p=np.zeros(size); m=np.zeros(size); p[bit]=marginal[key[bit]]; m[~bit]=marginal[key[~bit]]
    return p,m

def distances(n,edges,source):
    adj=[set() for _ in range(n)]
    for i,j in edges: adj[i].add(j); adj[j].add(i)
    d=[99]*n; d[source]=0; q=[source]
    for x in q:
        for y in adj[x]:
            if d[y]==99: d[y]=d[x]+1; q.append(y)
    return d

def run_case(n,graph,T,norm,source=0,tmax=8,nt=17):
    edges=make_edges(n,graph); s,E,Q=model(n,edges,T,norm); p,m=pair(s,E,source,T)
    ts=np.linspace(0,tmax,nt)
    a=expm_multiply(Q,p,start=0,stop=tmax,num=nt,endpoint=True)
    b=expm_multiply(Q,m,start=0,stop=tmax,num=nt,endpoint=True)
    d=distances(n,edges,source); out=[]
    for node in range(n):
        mask=s[:,node]>0
        inf=np.array([abs(x[mask].sum()-y[mask].sum()) for x,y in zip(a,b)])
        k=int(inf.argmax())
        out.append(dict(n=n,graph=graph,T=T,normalization=norm,source=source,node=node,distance=d[node],
            peak_influence=float(inf[k]),peak_time=float(ts[k]),auc=float(np.trapezoid(inf,ts)),
            influence_t2=float(inf[np.argmin(abs(ts-2))]),influence_t8=float(inf[-1])))
    return out

def uncoupled_control(n=8,tmax=8,nt=17):
    size=1<<n; ids=np.arange(size,dtype=np.uint32); rr=[];cc=[];vv=[]
    for i in range(n):
        rr.append((ids^(1<<i)).astype(np.int64)); cc.append(ids.astype(np.int64)); vv.append(np.full(size,.5))
    rr=np.concatenate(rr);cc=np.concatenate(cc);vv=np.concatenate(vv)
    diag=np.zeros(size);np.add.at(diag,cc,-vv)
    rr=np.concatenate([rr,ids.astype(np.int64)]);cc=np.concatenate([cc,ids.astype(np.int64)]);vv=np.concatenate([vv,diag])
    Q=csr_matrix((vv,(rr,cc)),shape=(size,size)); bit=(ids&1).astype(bool)
    p=np.zeros(size);m=np.zeros(size);p[bit]=2/size;m[~bit]=2/size
    ts=np.linspace(0,tmax,nt)
    a=expm_multiply(Q,p,start=0,stop=tmax,num=nt);b=expm_multiply(Q,m,start=0,stop=tmax,num=nt)
    out=[]
    for node in range(n):
        mask=((ids>>node)&1).astype(bool)
        inf=np.array([abs(x[mask].sum()-y[mask].sum()) for x,y in zip(a,b)])
        out.append(dict(node=node,peak_influence=float(inf.max()),auc=float(np.trapezoid(inf,ts))))
    return out

def main():
    rows=[]
    for n in (8,10,12):
        for g in ("ring","circulant3","hub_ring"):
            for T in (.2,.3,.6):
                for norm in ("fixed_total","fixed_edge"): rows.extend(run_case(n,g,T,norm))
    for g in ("ring","circulant3"):
        for norm in ("fixed_total","fixed_edge"): rows.extend(run_case(16,g,.3,norm))
    for n in (8,12):
        for source in (0,1):
            for norm in ("fixed_total","fixed_edge"): rows.extend(run_case(n,"hub_ring",.3,norm,source))
    pd.DataFrame(rows).to_csv("omega_v27_causal_influence.csv",index=False,float_format="%.10f")
    pd.DataFrame(uncoupled_control()).to_csv("omega_v27_uncoupled_control.csv",index=False)
    print("node-level rows:",len(rows))
    print("uncoupled control:",uncoupled_control())

if __name__=="__main__": main()
