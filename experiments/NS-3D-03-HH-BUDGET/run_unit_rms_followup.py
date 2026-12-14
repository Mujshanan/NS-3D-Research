"""Predeclared unit-RMS NS-3D-03 follow-up matrix.

This is a separate protocol from the earlier unnormalized 24-field run.
"""
from __future__ import annotations
import csv, hashlib, json, platform
from itertools import product
from pathlib import Path
import numpy as np

N=24
KMAX_VALUES=(3,4,5)
KC_VALUES=(1.0,2.0,3.0)
SEEDS=(11,23,37,53,71)
NU=0.1
TOL=1e-9
coords=[np.fft.fftfreq(N)*N for _ in range(3)]
kx,ky,kz=np.meshgrid(*coords,indexing="ij")
K=np.stack((kx,ky,kz),axis=-1).astype(float)
K2=np.sum(K*K,axis=-1)
KNORM=np.sqrt(K2)

def inv(arr):
    return np.fft.ifftn(arr,axes=(0,1,2))*N**3

def make_field(seed,kmax):
    rng=np.random.default_rng(seed)
    u0=rng.standard_normal((N,N,N,3))
    uh0=np.fft.fftn(u0,axes=(0,1,2))/N**3
    ku=np.sum(K*uh0,axis=-1)
    uh=uh0-np.divide(K*ku[...,None],K2[...,None],
        out=np.zeros_like(uh0),where=K2[...,None]>0)
    uh[K2>kmax**2]=0.0
    uh[0,0,0,:]=0.0
    up=inv(uh).real
    urms=float(np.sqrt(np.mean(np.sum(up*up,axis=-1))))
    if not np.isfinite(urms) or urms==0:
        raise ValueError("Degenerate generated velocity field")
    return uh/urms,urms

def evaluate_case(seed,kmax,kc):
    uh,urms=make_field(seed,kmax)
    wh=1j*np.cross(K,uh)
    Sh=0.5j*(K[..., :,None]*uh[...,None,:]+K[...,None,:]*uh[..., :,None])
    u=inv(uh).real
    w=inv(wh).real
    S=inv(Sh).real
    Pphys=float(np.mean(np.einsum("...i,...ij,...j->...",w,S,w)))
    highmask=(KNORM>kc+1e-12)&(K2>0)
    whhi=wh*highmask[...,None]
    whi=inv(whhi).real
    E1=0.5*float(np.mean(np.sum(w*w,axis=-1)))
    E1H=0.5*float(np.mean(np.sum(whi*whi,axis=-1)))
    gradwhhi=1j*K[..., :,None]*whhi[...,None,:]
    gradwh=1j*K[..., :,None]*wh[...,None,:]
    gradwhi=inv(gradwhhi).real
    gradw=inv(gradwh).real
    D2H=float(np.mean(np.sum(gradwhi**2,axis=(3,4))))
    D2=float(np.mean(np.sum(gradw**2,axis=(3,4))))
    modes={}
    for i,j,l in product(range(N),repeat=3):
        q=(int(coords[0][i]),int(coords[1][j]),int(coords[2][l]))
        if 0<np.linalg.norm(q)<=kmax+1e-12 and np.linalg.norm(wh[i,j,l,:])>1e-14:
            modes[q]=(wh[i,j,l,:].copy(),Sh[i,j,l,:,:].copy())
    def ishigh(q):
        return np.linalg.norm(q)>kc+1e-12
    phhh=0j
    nhhh=0
    for a in modes:
        if not ishigh(a): continue
        wa=modes[a][0]
        for b in modes:
            if not ishigh(b): continue
            c=(-a[0]-b[0],-a[1]-b[1],-a[2]-b[2])
            if c not in modes or not ishigh(c): continue
            phhh+=np.dot(wa,modes[b][1]@modes[c][0])
            nhhh+=1
    ptriad=0j
    for a in modes:
        wa=modes[a][0]
        for b in modes:
            c=(-a[0]-b[0],-a[1]-b[1],-a[2]-b[2])
            if c in modes:
                ptriad+=np.dot(wa,modes[b][1]@modes[c][0])
    identity_error=abs(Pphys-float(ptriad.real))
    denom=E1H**2*E1/(NU**3)
    creq=abs(float(phhh.real))/denom if denom>0 else float("nan")
    visc=abs(float(phhh.real))/(NU*D2H) if D2H>0 else float("nan")
    div=float(np.max(np.abs(np.sum(K*uh,axis=-1))))
    neg=(-np.arange(N))%N
    herm=float(np.max(np.abs(uh-np.conj(uh[np.ix_(neg,neg,neg)]))))
    reality=max(float(np.max(np.abs(inv(uh).imag))),
        float(np.max(np.abs(inv(wh).imag))),float(np.max(np.abs(inv(Sh).imag))))
    return {"seed":seed,"Kmax":kmax,"Kc":kc,"modes":len(modes),
        "P_total":Pphys,"P_HHH":float(phhh.real),"P_HHH_imag":float(phhh.imag),
        "E1":E1,"E1_H":E1H,"D2":D2,"D2_H":D2H,
        "abs_P_HHH_over_nuD2H":visc,"C_HH_required_eta0":creq,
        "HHH_triads":nhhh,"identity_error":identity_error,
        "velocity_rms_before_normalization":urms,
        "velocity_rms_after_normalization":float(np.sqrt(np.mean(np.sum(u*u,axis=-1)))),
        "divergence_residual":div,"Hermitian_residual":herm,
        "reality_residual":reality}

def main():
    rows=[]
    for kmax in KMAX_VALUES:
        for seed in SEEDS:
            for kc in KC_VALUES:
                if kc<kmax:
                    rows.append(evaluate_case(seed,kmax,kc))
    if len(rows)!=30: raise AssertionError(f"Expected 30 cases, got {len(rows)}")
    numeric=("P_total","P_HHH","E1","E1_H","D2","D2_H","identity_error",
        "C_HH_required_eta0","abs_P_HHH_over_nuD2H")
    if not np.isfinite(np.array([[r[k] for k in numeric] for r in rows])).all():
        raise AssertionError("Non-finite diagnostic output")
    maxerr=max(r["identity_error"] for r in rows)
    if maxerr>=TOL: raise AssertionError(f"Physical/triad identity error {maxerr}")
    if max(max(r["divergence_residual"],r["Hermitian_residual"],r["reality_residual"])
        for r in rows)>1e-10: raise AssertionError("Field constraint/reality residual")
    groups=[]
    for kmax in KMAX_VALUES:
        for kc in KC_VALUES:
            sample=[r for r in rows if r["Kmax"]==kmax and r["Kc"]==kc]
            if not sample: continue
            absP=[abs(r["P_HHH"]) for r in sample]
            cs=[r["C_HH_required_eta0"] for r in sample]
            vs=[r["abs_P_HHH_over_nuD2H"] for r in sample]
            groups.append({"Kmax":kmax,"Kc":kc,"cases":len(sample),
                "mean_abs_P_HHH":float(np.mean(absP)),"max_abs_P_HHH":float(np.max(absP)),
                "mean_C_required":float(np.mean(cs)),"max_C_required":float(np.max(cs)),
                "mean_HH_viscous_ratio":float(np.mean(vs)),
                "max_HH_viscous_ratio":float(np.max(vs))})
    outdir=Path("results/raw"); outdir.mkdir(parents=True,exist_ok=True)
    payload={"experiment":"NS-3D-03-unit-RMS-followup",
        "classification":"PREDECLARED_FINITE_SAMPLE_DIAGNOSTIC",
        "normalization":"each generated velocity field scaled to unit spatial RMS",
        "N":N,"KMAX_VALUES":list(KMAX_VALUES),"KC_VALUES":list(KC_VALUES),
        "SEEDS":list(SEEDS),"nu":NU,"tolerance":TOL,"case_count":len(rows),
        "high_definition":"|k| > Kc; nonzero modes outside spherical Kmax have zero coefficients",
        "C_definition":"nu^3*abs(P_HHH)/(E1_H^2*E1), eta_2=0",
        "max_physical_triad_identity_error":maxerr,
        "max_constraint_or_reality_residual":max(max(r["divergence_residual"],
            r["Hermitian_residual"],r["reality_residual"]) for r in rows),
        "cutoff_summary":groups,"cases":rows,
        "interpretation":"Finite sample only; no fitted or universal constant.",
        "python":platform.python_version(),"numpy":np.__version__}
    raw=outdir/"NS-3D-03-unit-RMS.json"
    rawtext=json.dumps(payload,indent=2,sort_keys=True)+"\n"
    raw.write_text(rawtext,encoding="utf-8")
    digest=hashlib.sha256(rawtext.encode()).hexdigest()
    raw.with_suffix(".json.sha256").write_text(f"{digest}  {raw.name}\n")
    casecsv=outdir/"NS-3D-03-unit-RMS-cases.csv"
    with casecsv.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    sumcsv=outdir/"NS-3D-03-unit-RMS-summary.csv"
    with sumcsv.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(groups[0]))
        writer.writeheader(); writer.writerows(groups)
    print(json.dumps({"raw":str(raw),"sha256":digest,"case_count":len(rows),
        "max_identity_error":maxerr,"max_C_required_eta0":max(r["C_HH_required_eta0"] for r in rows),
        "cutoff_summary":groups},indent=2))

if __name__=="__main__": main()
