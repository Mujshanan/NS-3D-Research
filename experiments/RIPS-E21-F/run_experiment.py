"""RIPS-E21-F phase-conditioned observation-fibre experiment."""
from __future__ import annotations
import csv, hashlib, importlib.util, json, os, platform
from itertools import product
from functools import lru_cache
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
C_PATH=ROOT/"experiments"/"RIPS-E21-C"/"run_experiment.py"
CSPEC=importlib.util.spec_from_file_location("rips_e21c_source",C_PATH)
E21C=importlib.util.module_from_spec(CSPEC)
assert CSPEC.loader is not None
CSPEC.loader.exec_module(E21C)
E20=E21C.E20
N=E21C.N
SIDES=(4,8,16)
EPS=E21C.EPSILON_SENSOR
RANK_TOL=1e-12
INITIAL_TOL=1e-10
BASE_DT=E21C.BASELINE_DT
BASE_SAMPLE=E21C.BASELINE_SAMPLE_INTERVAL
REFINED_DT=E21C.REFINED_DT
REFINED_SAMPLE=E21C.REFINED_SAMPLE_INTERVAL

def layouts(side):
    step=N//side
    out=[]
    for dx,dy in product(range(step),repeat=2):
        x=(dx+np.arange(side)*step)%N
        y=(dy+np.arange(side)*step)%N
        sensors=tuple((int(i),int(j)) for i in x for j in y)
        out.append({"dx":dx,"dy":dy,"phase_index":dx*step+dy,
                    "x_indices":x,"y_indices":y,"sensors":sensors})
    return out

def _make_base_uncached(nu,seed):
    rng=np.random.default_rng(seed)
    common=np.fft.fft2(rng.standard_normal((N,N)))*E20.low_mask(4)
    y=2*np.pi*np.arange(N)/N
    laminar=np.fft.fft2(-E20.FORCE/nu*np.cos(y)[None,:]*np.ones((N,1)))
    base=E20.DEALIAS*(common+laminar)
    base[E20.ZERO]=0.0
    return base,E20.spectral_norm(base)

@lru_cache(maxsize=None)
def _cached_base(nu,seed):
    base,base_rms=_make_base_uncached(nu,seed)
    base.setflags(write=False)
    return base,base_rms

def make_base(nu,seed,use_cache=True):
    return _cached_base(float(nu),int(seed)) if use_cache else _make_base_uncached(nu,seed)

@lru_cache(maxsize=None)
def _cached_observation_rowspace(side,dx,dy):
    step=N//side
    x=(dx+np.arange(side)*step)%N
    y=(dy+np.arange(side)*step)%N
    sensors=tuple((int(i),int(j)) for i in x for j in y)
    A=E21C.observation_matrix(sensors)
    _,singular,vh=np.linalg.svd(A,full_matrices=False)
    rank=int(np.sum(singular>singular[0]*RANK_TOL))
    rowspace=vh[:rank].copy()
    rowspace.setflags(write=False)
    sigma_min=float(singular[rank-1]) if rank else 0.0
    return rowspace,rank,sigma_min

def _observation_rowspace(layout,side,use_cache=True):
    if use_cache:
        return _cached_observation_rowspace(side,int(layout["dx"]),int(layout["dy"]))
    A=E21C.observation_matrix(layout["sensors"])
    _,singular,vh=np.linalg.svd(A,full_matrices=False)
    rank=int(np.sum(singular>singular[0]*RANK_TOL))
    return vh[:rank],rank,float(singular[rank-1]) if rank else 0.0

def clear_caches():
    _cached_base.cache_clear()
    _cached_observation_rowspace.cache_clear()

def project_perturbation(seed,target_rms,rowspace,sensors):
    rng=np.random.default_rng(seed)
    coeff=rng.standard_normal(E21C.BASIS.shape[0])
    coeff-=rowspace.T@(rowspace@coeff)
    field=(coeff@E21C.BASIS_FLAT).reshape(N,N)
    field_rms=float(np.sqrt(np.mean(field**2)))
    if not np.isfinite(field_rms) or field_rms<=1e-12:
        raise RuntimeError("degenerate phase-specific nullspace perturbation")
    field*=target_rms/field_rms
    residual=E21C.sample_field(field,sensors)
    relative=float(np.max(np.abs(residual))/max(target_rms,1e-30))
    if relative>INITIAL_TOL:
        raise RuntimeError(f"phase nullspace residual {relative} exceeds tolerance")
    return field,relative

def make_phase_pair(nu,seed,level,side,layout,use_cache=True):
    base,base_rms=make_base(nu,seed,use_cache=use_cache)
    rowspace,rank,sigma_min=_observation_rowspace(layout,side,use_cache=use_cache)
    target=level*base_rms
    phase_index=layout["phase_index"]
    # Distinct, deterministic streams for each template, density and phase.
    phase_code=(side*100000+layout["dx"]*1000+layout["dy"]*10)
    pseed=int(seed+100003+phase_code)
    qseed=int(seed+200003+phase_code)
    p,pres=project_perturbation(pseed,target,rowspace,layout["sensors"])
    q,qres=project_perturbation(qseed,target,rowspace,layout["sensors"])
    a=E20.DEALIAS*(base+np.fft.fft2(p))
    b=E20.DEALIAS*(base+np.fft.fft2(q))
    a[E20.ZERO]=b[E20.ZERO]=0.0
    fa,fb=np.fft.ifft2(a).real,np.fft.ifft2(b).real
    initial=float(np.sqrt(np.mean((E21C.sample_field(fa,layout["sensors"])-
                                    E21C.sample_field(fb,layout["sensors"]))**2))/max(base_rms,1e-30))
    full_gap=float(E20.spectral_norm(a-b)/max(base_rms,1e-30))
    if initial>INITIAL_TOL: raise RuntimeError(f"initial fibre mismatch {initial}")
    if not np.isfinite(full_gap) or full_gap<=0: raise RuntimeError("pair states are not distinct")
    meta={
      "pair_template_id":f"nu{nu:.3f}_seed{seed}_alpha{level:.2f}",
      "pair_id":f"nu{nu:.3f}_seed{seed}_alpha{level:.2f}_m{side}_dx{layout['dx']}_dy{layout['dy']}",
      "nu":nu,"seed":seed,"perturbation_level":level,"sensor_side":side,
      "sensor_count":side*side,"phase_dx":layout["dx"],"phase_dy":layout["dy"],
      "phase_index":phase_index,"base_rms":base_rms,"target_perturbation_rms":target,
      "initial_sensor_mismatch_normalized":initial,"full_state_gap_normalized":full_gap,
      "observation_rank":rank,"observation_nullity":int(E21C.BASIS.shape[0]-rank),
      "singular_value_min_retained":sigma_min,
      "p_null_residual_relative":pres,"q_null_residual_relative":qres,
      "p_seed":pseed,"q_seed":qseed}
    return a,b,meta

def evaluate_pair(a,b,meta,dt=BASE_DT,sample_interval=BASE_SAMPLE):
    ta,tb=E21C.integrate_pair(a,b,meta["nu"],dt,sample_interval)
    sensors=tuple((int(i),int(j)) for i in
        (meta["phase_dx"]+np.arange(meta["sensor_side"])*(N//meta["sensor_side"]))%N
        for j in (meta["phase_dy"]+np.arange(meta["sensor_side"])*(N//meta["sensor_side"]))%N)
    gaps=[];points=[]
    base=max(meta["base_rms"],1e-30)
    for (_,za),(_,zb) in zip(ta,tb):
        delta=np.fft.ifft2(za-zb).real
        sampled=E21C.sample_field(delta,sensors)
        gaps.append(float(np.sqrt(np.mean(sampled**2))/base))
        points.append(float(np.max(np.abs(sampled))/base))
    imax=int(np.argmax(gaps))
    return {
      **meta,"dt":dt,"sample_interval":sample_interval,"sample_count":len(ta),
      "D0":gaps[0],"D_sensor":gaps[imax],"D_sensor_time":float(ta[imax][0]),
      "max_pointwise_sensor_gap_normalized":max(points),
      "sampled_violation":bool(gaps[imax]>EPS),
      "classification":"FINITE_DIMENSIONAL_PHASE_CONDITIONED_FIBRE_OUTCOME"}

def refinement_layouts(side):
    step=N//side
    raw=[(0,0),(step//2,0),(0,step//2),(step//2,step//2)]
    return [(dx,dy) for dx,dy in dict.fromkeys(raw)]

def run():
    baseline=[];refined=[]
    for side in SIDES:
      for layout in layouts(side):
       for nu in E21C.NU_VALUES:
        for seed in E21C.SEEDS:
         for level in E21C.PERTURBATION_LEVELS:
          a,b,meta=make_phase_pair(nu,seed,level,side,layout)
          baseline.append(evaluate_pair(a,b,meta))
          if seed==111 and (layout["dx"],layout["dy"]) in refinement_layouts(side):
              refined.append(evaluate_pair(a,b,meta,REFINED_DT,REFINED_SAMPLE))
    expected=sum(len(layouts(side)) for side in SIDES)*24
    if len(baseline)!=expected or expected!=4536:
        raise RuntimeError(f"baseline cardinality mismatch: {len(baseline)}")
    if len({r["pair_id"] for r in baseline})!=4536:
        raise RuntimeError("phase-conditioned pair IDs are not unique")
    if len(refined)!=48:
        raise RuntimeError(f"refinement cardinality mismatch: {len(refined)}")
    for side in SIDES:
        subset=[r for r in baseline if r["sensor_side"]==side]
        if len(subset)!=24*len(layouts(side)): raise RuntimeError("density cardinality mismatch")
        if max(r["initial_sensor_mismatch_normalized"] for r in subset)>INITIAL_TOL:
            raise RuntimeError("initial fibre tolerance exceeded")
    refinement=[]
    for rr in refined:
        old=next(r for r in baseline if r["pair_id"]==rr["pair_id"])
        refinement.append({"pair_id":rr["pair_id"],"sensor_count":rr["sensor_count"],
          "phase_dx":rr["phase_dx"],"phase_dy":rr["phase_dy"],
          "D_sensor_baseline":old["D_sensor"],"D_sensor_refined":rr["D_sensor"],
          "relative_change":abs(rr["D_sensor"]-old["D_sensor"])/max(abs(old["D_sensor"]),1e-12),
          "classification_changed":rr["sampled_violation"]!=old["sampled_violation"]})
    summaries={}
    for side in SIDES:
        subset=[r for r in baseline if r["sensor_side"]==side]
        summaries[str(side*side)]={
          "phase_count":len(layouts(side)),"pair_phase_count":len(subset),
          "initial_mismatch_max":max(r["initial_sensor_mismatch_normalized"] for r in subset),
          "D_sensor":{"min":min(r["D_sensor"] for r in subset),
            "median":float(np.median([r["D_sensor"] for r in subset])),
            "max":max(r["D_sensor"] for r in subset)},
          "violations":sum(r["sampled_violation"] for r in subset),
          "total":len(subset),
          "phase_summaries":[
            {"dx":layout["dx"],"dy":layout["dy"],
             "median_D_sensor":float(np.median([r["D_sensor"] for r in subset
                if r["phase_dx"]==layout["dx"] and r["phase_dy"]==layout["dy"]])),
             "violation_count":sum(r["sampled_violation"] for r in subset
                if r["phase_dx"]==layout["dx"] and r["phase_dy"]==layout["dy"]),
             "pair_count":24} for layout in layouts(side)]}
    return {
      "experiment":"RIPS-E21-F",
      "classification":"FINITE_DIMENSIONAL_PHASE_CONDITIONED_OBSERVATION_FIBRE_AUDIT",
      "source_experiments":["RIPS-E21-C","RIPS-E21-D","RIPS-E21-E"],
      "source_commits":{"E21-C":"891daa6367100bcfd648a578908bd5c01249fbcf",
        "E21-E":"49cb446ab19db2f5943b1bfc03e12a36941e1313"},
      "configuration":{"N":N,"horizon":E21C.HORIZON,"viscosities":list(E21C.NU_VALUES),
        "seeds":list(E21C.SEEDS),"perturbation_levels":list(E21C.PERTURBATION_LEVELS),
        "sensor_sides":list(SIDES),"phase_counts":{str(s):len(layouts(s)) for s in SIDES},
        "pair_template_count":24,"phase_conditioned_pair_count":len(baseline),
        "epsilon_sensor":EPS,"initial_fibre_tolerance":INITIAL_TOL,
        "rank_relative_tolerance":RANK_TOL,"baseline_dt":BASE_DT,
        "baseline_sample_interval":BASE_SAMPLE,"refined_dt":REFINED_DT,
        "refined_sample_interval":REFINED_SAMPLE},
      "summaries":summaries,"baseline_rows":baseline,
      "refinement_count":len(refined),"refinement_rows":refined,
      "refinement_summary":{"max_relative_change":max(r["relative_change"] for r in refinement),
        "median_relative_change":float(np.median([r["relative_change"] for r in refinement])),
        "classification_changes":sum(r["classification_changed"] for r in refinement)},
      "interpretation_boundary":"Each phase has its own independently generated pair in that phase's observation fibre. The underlying states differ across phases, so phase outcomes are not repeated measurements of the same pair and do not isolate a causal phase effect. Finite-dimensional finite-horizon empirical evidence only; no all-pairs or continuum certificate.",
      "provenance":{"git_commit":os.environ.get("GITHUB_SHA","local-unrecorded"),
        "python":platform.python_version(),"numpy":np.__version__}}

def main():
    result=run()
    out=ROOT/"results"/"raw";out.mkdir(parents=True,exist_ok=True)
    payload=json.dumps(result,indent=2,sort_keys=True)+"\n"
    path=out/"RIPS-E21-F.json";path.write_text(payload,encoding="utf-8")
    digest=hashlib.sha256(payload.encode()).hexdigest()
    path.with_suffix(".json.sha256").write_text(f"{digest}  {path.name}\n",encoding="utf-8")
    (out/"RIPS-E21-F-ci-run.txt").write_text(os.environ.get("GITHUB_RUN_ID","local-unrecorded")+"\n")
    for name,rows in (("pair-phase",result["baseline_rows"]),("refinement",result["refinement_rows"])):
        fields=list(dict.fromkeys(k for row in rows for k in row))
        with (out/f"RIPS-E21-F-{name}.csv").open("w",newline="",encoding="utf-8") as f:
            writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
    print(json.dumps({"experiment":result["experiment"],"outcomes":len(result["baseline_rows"]),
      "summaries":result["summaries"],"refinement_summary":result["refinement_summary"],
      "sha256":digest},indent=2))

if __name__=="__main__":main()
