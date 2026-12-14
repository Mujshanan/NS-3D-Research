"""Recovered source supplied from the former Deepnote NS-3D-02 notebook.

This file preserves the supplied experiment implementation. It is not a
claim that the original Deepnote execution environment or output artifacts
were recovered.
"""
import numpy as np
from itertools import product

N, KMAX, KC, SEED = 24, 3, 1.5, 20261205
rng = np.random.default_rng(SEED)
coords = [np.fft.fftfreq(N)*N for _ in range(3)]
kx,ky,kz = np.meshgrid(*coords, indexing="ij")
K = np.stack([kx,ky,kz], axis=-1).astype(float)
K2 = np.sum(K*K, axis=-1)
u0 = rng.standard_normal((N,N,N,3))
uh0 = np.fft.fftn(u0, axes=(0,1,2))/N**3
ku = np.sum(K*uh0, axis=-1)
uh = uh0 - np.divide(K*ku[...,None], K2[...,None], out=np.zeros_like(uh0), where=K2[...,None]>0)
uh[K2>KMAX**2] = 0
uh[0,0,0,:] = 0
for i,j,l in product(range(N), repeat=3):
    ii,jj,ll = (-i)%N,(-j)%N,(-l)%N
    if (i,j,l) <= (ii,jj,ll):
        z=0.5*(uh[i,j,l,:]+np.conj(uh[ii,jj,ll,:]))
        uh[i,j,l,:],uh[ii,jj,ll,:]=z,np.conj(z)
ku=np.sum(K*uh,axis=-1)
uh=uh-np.divide(K*ku[...,None],K2[...,None],out=np.zeros_like(uh),where=K2[...,None]>0)
uh[K2>KMAX**2]=0
uh[0,0,0,:]=0
wh=1j*np.cross(K,uh)
Sh=0.5j*(K[..., :,None]*uh[...,None,:]+K[...,None,:]*uh[..., :,None])
def inv(arr):
    return np.fft.ifftn(arr,axes=(0,1,2))*N**3
u=inv(uh).real
w=inv(wh).real
S=inv(Sh).real
P_phys=float(np.mean(np.einsum("...i,...ij,...j->...",w,S,w)))
modes={}
for i,j,l in product(range(N),repeat=3):
    q=(int(coords[0][i]),int(coords[1][j]),int(coords[2][l]))
    if 0<np.linalg.norm(q)<=KMAX+1e-12:
        modes[q]=(wh[i,j,l,:].copy(),Sh[i,j,l,:,:].copy())
def low(q):
    return np.linalg.norm(q)<=KC+1e-12
patterns=["LLL","LLH","LHL","LHH","HLL","HLH","HHL","HHH"]
ps={q:0.0+0.0j for q in patterns}
counts={q:0 for q in patterns}
for a in modes:
    wa=modes[a][0]
    for b in modes:
        c=(-a[0]-b[0],-a[1]-b[1],-a[2]-b[2])
        if c not in modes:
            continue
        tag=("L" if low(a) else "H")+("L" if low(b) else "H")+("L" if low(c) else "H")
        ps[tag]+=np.dot(wa,modes[b][1]@modes[c][0])
        counts[tag]+=1
six={
 "LLL":ps["LLL"],"LLH_pair":ps["LLH"]+ps["HLL"],"LHL":ps["LHL"],
 "LHH_pair":ps["LHH"]+ps["HHL"],"HLH":ps["HLH"],"HHH":ps["HHH"]}
four={"LL":six["LLL"],"B":six["LLH_pair"]+six["LHL"],
      "LH":six["LHH_pair"]+six["HLH"],"HH":six["HHH"]}
P_all=sum(ps.values())
P_six=sum(six.values())
P_four=sum(four.values())
neg=(-np.arange(N))%N
herm=float(np.max(np.abs(uh-np.conj(uh[np.ix_(neg,neg,neg)]))))
div=float(np.max(np.abs(np.sum(K*uh,axis=-1))))
print("NS-3D-02 / INDEPENDENT IDENTITY")
print("N,KMAX,KC,seed =",N,KMAX,KC,SEED,"support modes =",len(modes))
print("counts (8 patterns) =",counts)
print("six symmetric terms =",{k:float(v.real) for k,v in six.items()})
print("four aggregate pathways =",{k:float(v.real) for k,v in four.items()})
print("P physical =",P_phys,"P triad =",float(P_all.real))
print("physical-triad error =",abs(P_phys-P_all.real))
print("8-to-6 error =",abs(P_all.real-P_six.real),"6-to-4 error =",abs(P_six.real-P_four.real))
print("Hermitian =",herm,"divergence =",div,"imaginary =",abs(P_all.imag))
tol=1e-9*max(1.0,abs(P_phys))
assert abs(P_phys-P_all.real)<=tol and abs(P_all.real-P_six.real)<=tol and abs(P_six.real-P_four.real)<=tol
assert herm<1e-10 and div<1e-10 and abs(P_all.imag)<=tol
nu=0.1
E1=0.5*float(np.mean(np.sum(w*w,axis=-1)))
grad_wh=1j*K[..., :,None]*wh[...,None,:]
grad_w=inv(grad_wh).real
D2=float(np.mean(np.sum(grad_w**2,axis=(3,4))))
print("E1 =",E1,"D2 =",D2,"nu =",nu,"P/(nu D2) =",abs(P_phys)/(nu*D2))
