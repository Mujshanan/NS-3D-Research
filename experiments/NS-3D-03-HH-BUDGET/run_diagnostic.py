"""NS-3D-03 finite-sample HHH budget and initial-field robustness audit."""
from __future__ import annotations
import hashlib, json, platform
from itertools import product
from pathlib import Path
import numpy as np

NU = 0.1
ETA2_VALUES = (0.0,)
BASE_CONFIGS = (
    (16, 2, 1.5), (16, 3, 1.5),
    (24, 3, 1.5), (24, 4, 2.5),
    (32, 4, 1.5), (32, 4, 2.5),
    (32, 5, 2.5), (32, 5, 3.5),
)
SEEDS = tuple(range(20261214, 20261217))
CASES = tuple((n, kmax, kc, seed)
    for n, kmax, kc in BASE_CONFIGS for seed in SEEDS)

def field(n, kmax, seed):
    rng = np.random.default_rng(seed)
    coords = np.fft.fftfreq(n) * n
    kx, ky, kz = np.meshgrid(coords, coords, coords, indexing="ij")
    K = np.stack((kx, ky, kz), axis=-1).astype(float)
    K2 = np.sum(K*K, axis=-1)
    u0 = rng.standard_normal((n,n,n,3))
    uh0 = np.fft.fftn(u0, axes=(0,1,2)) / n**3
    ku = np.sum(K*uh0, axis=-1)
    uh = uh0 - np.divide(K*ku[...,None], K2[...,None],
        out=np.zeros_like(uh0), where=K2[...,None] > 0)
    uh[K2 > kmax**2] = 0
    uh[0,0,0,:] = 0
    ku = np.sum(K*uh, axis=-1)
    uh = uh - np.divide(K*ku[...,None], K2[...,None],
        out=np.zeros_like(uh), where=K2[...,None] > 0)
    uh[K2 > kmax**2] = 0
    uh[0,0,0,:] = 0
    wh = 1j*np.cross(K, uh)
    Sh = 0.5j*(K[..., :,None]*uh[...,None,:] + uh[..., :,None]*K[...,None,:])
    def inv(a):
        return np.fft.ifftn(a, axes=(0,1,2))*n**3
    u,w,S = inv(uh),inv(wh),inv(Sh)
    neg = (-np.arange(n)) % n
    return (K,K2,uh,wh,Sh,u.real,w.real,S.real,
        float(np.max(np.abs(np.sum(K*uh,axis=-1)))),
        float(np.max(np.abs(uh-np.conj(uh[np.ix_(neg,neg,neg)])))),
        max(float(np.max(np.abs(u.imag))),float(np.max(np.abs(w.imag))),
            float(np.max(np.abs(S.imag)))))

def triads(n, wh, Sh, kmax, kc):
    coords = np.fft.fftfreq(n)*n
    modes = {}
    for i,j,l in product(range(n),repeat=3):
        q=(int(coords[i]),int(coords[j]),int(coords[l]))
        if 0 < np.linalg.norm(q) <= kmax+1e-12:
            modes[q]=(wh[i,j,l,:],Sh[i,j,l,:,:])
    total=0j
    hhh=0j
    count=0
    for a,b in product(modes,repeat=2):
        c=(-a[0]-b[0],-a[1]-b[1],-a[2]-b[2])
        if c not in modes:
            continue
        term=np.dot(modes[a][0],modes[b][1]@modes[c][0])
        total += term
        if all(np.linalg.norm(q)>kc+1e-12 for q in (a,b,c)):
            hhh += term
            count += 1
    return len(modes),total,hhh,count

def run_case(n,kmax,kc,seed,nu=NU,eta2_values=ETA2_VALUES):
    K,K2,uh,wh,Sh,u,w,S,div,herm,reality=field(n,kmax,seed)
    nmodes,pfull,phhh,nhhh=triads(n,wh,Sh,kmax,kc)
    pphys=float(np.mean(np.einsum("...i,...ij,...j->...",w,S,w)))
    mask=(K2>kc**2+1e-12)&(K2<=kmax**2+1e-12)
    wh2=np.sum(np.abs(wh)**2,axis=-1)
    e1=0.5*float(np.sum(wh2))
    e1h=0.5*float(np.sum(wh2[mask]))
    d2h=float(np.sum(K2[mask]*wh2[mask]))
    denom=e1h**2*e1
    if denom<=0 or not np.isfinite(denom):
        raise ValueError("Degenerate field: E1_H^2 E1 must be positive")
    eta={}
    for eta2 in eta2_values:
        excess=abs(float(phhh.real))-eta2*nu*d2h
        c_req=nu**3*max(0.0,excess)/denom
        eta[str(eta2)]={"eta2":eta2,"C_required":c_req,
            "signed_threshold":nu**3*excess/denom}
    return {"N":n,"KMAX":kmax,"KC":kc,"seed":seed,"nu":nu,
        "support_nonzero_modes":nmodes,"HHH_ordered_triads":nhhh,
        "P_physical":pphys,"P_full_triad_real":float(pfull.real),
        "P_full_triad_imag":float(pfull.imag),"P_HHH_real":float(phhh.real),
        "P_HHH_imag":float(phhh.imag),
        "full_physical_triad_abs_error":abs(pphys-float(pfull.real)),
        "E1":e1,"E1_H":e1h,"D2_H":d2h,"eta2_diagnostics":eta,
        "divergence_residual":div,"Hermitian_residual":herm,
        "reality_residual":reality}

def main():
    for n,kmax,_,_ in CASES:
        if n<=3*kmax:
            raise ValueError(f"Aliasing guard failed: N={n} <= 3*KMAX={3*kmax}")
    rows=[run_case(*case) for case in CASES]
    err=max(r["full_physical_triad_abs_error"] for r in rows)
    residual=max(max(r["divergence_residual"],r["Hermitian_residual"],
        r["reality_residual"]) for r in rows)
    tol=2e-10*max(1.0,max(abs(r["P_physical"]) for r in rows))
    if err>tol:
        raise AssertionError(f"physical/triad mismatch {err} > {tol}")
    if residual>2e-10:
        raise AssertionError(f"field constraint/reality residual {residual}")
    grouped = []
    for n, kmax, kc in BASE_CONFIGS:
        sample = [r["eta2_diagnostics"]["0.0"]["C_required"] for r in rows
                  if (r["N"], r["KMAX"], r["KC"]) == (n, kmax, kc)]
        grouped.append({"N":n,"KMAX":kmax,"KC":kc,"sample_count":len(sample),
            "C_required_min":float(np.min(sample)),
            "C_required_median":float(np.median(sample)),
            "C_required_max":float(np.max(sample))})
    data={"experiment":"NS-3D-03",
        "title":"HH Budget Cutoff and Initial-Field Robustness",
        "classification":"NEW_FINITE_SAMPLE_DIAGNOSTIC",
        "method":"real Gaussian fields, Leray projection, spherical Fourier truncation",
        "fft_convention":"uh=fftn(u)/N^3; inverse=ifftn(uh)*N^3",
        "triad_slots":["vorticity_k","strain_p","vorticity_q"],
        "high_definition":"|k| > KC within 0 < |k| <= KMAX",
        "aliasing_guard":"N > 3*KMAX for configured cubic products",
        "nu":NU,"eta2_values":list(ETA2_VALUES),"case_count":len(rows),
        "max_full_physical_triad_abs_error":err,
        "max_field_constraint_or_reality_residual":residual,
        "base_configuration_count":len(BASE_CONFIGS),
        "independent_fields_per_configuration":len(SEEDS),
        "configuration_summary_eta2_0":grouped,
        "cases":rows,"interpretation":"Finite-sample diagnostics only; no fitted constant or universal inequality.",
        "python":platform.python_version(),"numpy":np.__version__}
    out=Path("results/raw/NS-3D-03-hh-budget.json")
    out.parent.mkdir(parents=True,exist_ok=True)
    payload=json.dumps(data,indent=2,sort_keys=True)+"\n"
    out.write_text(payload,encoding="utf-8")
    digest=hashlib.sha256(payload.encode()).hexdigest()
    out.with_suffix(out.suffix+".sha256").write_text(f"{digest}  {out.name}\n",encoding="utf-8")
    print(json.dumps({"output":str(out),"sha256":digest,"case_count":len(rows),
        "max_full_physical_triad_abs_error":err,
        "max_C_required_eta2_0":max(r["eta2_diagnostics"]["0.0"]["C_required"] for r in rows),
        "case_coefficients":[{"N":r["N"],"KMAX":r["KMAX"],"KC":r["KC"],"seed":r["seed"],
            "P_HHH":r["P_HHH_real"],"E1_H":r["E1_H"],"D2_H":r["D2_H"],
            "C_required_eta2_0":r["eta2_diagnostics"]["0.0"]["C_required"]} for r in rows]},indent=2))

if __name__=="__main__":
    main()
