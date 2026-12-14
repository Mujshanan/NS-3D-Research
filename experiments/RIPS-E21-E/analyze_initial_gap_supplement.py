"""Exploratory E21-E supplement separating initial visibility from later increase."""
from __future__ import annotations
import csv, hashlib, importlib.util, json, os
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
MAIN=ROOT/"experiments"/"RIPS-E21-E"/"run_experiment.py"
SPEC=importlib.util.spec_from_file_location("rips_e21e_main",MAIN)
E21E=importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(E21E)
E21C=E21E.E21C
N=E21E.N
EPS=E21E.EPSILON_SENSOR

def evaluate_pair_initial_gap(a,b,meta):
    ta,tb=E21C.integrate_pair(a,b,meta["nu"],E21C.BASELINE_DT,E21C.BASELINE_SAMPLE_INTERVAL)
    base=max(float(meta["base_rms"]),1e-30)
    rows=[]
    for side in E21E.SIDES:
        layouts=E21E.phase_layouts(side)
        dx=np.asarray([v["dx"] for v in layouts],dtype=int)
        dy=np.asarray([v["dy"] for v in layouts],dtype=int)
        ix=np.stack([v["x_indices"] for v in layouts])
        iy=np.stack([v["y_indices"] for v in layouts])
        initial=np.fft.ifft2(ta[0][1]-tb[0][1]).real
        initial_samples=initial[ix[:,:,None],iy[:,None,:]]
        d0=np.sqrt(np.mean(initial_samples**2,axis=(1,2)))/base
        dmax=np.full(len(layouts),-1.0)
        for (_,za),(_,zb) in zip(ta,tb):
            delta=np.fft.ifft2(za-zb).real
            sampled=delta[ix[:,:,None],iy[:,None,:]]
            values=np.sqrt(np.mean(sampled**2,axis=(1,2)))/base
            dmax=np.maximum(dmax,values)
        for k in range(len(layouts)):
            rows.append({
              "pair_id":meta["pair_id"],"nu":meta["nu"],"seed":meta["seed"],
              "perturbation_level":meta["perturbation_level"],
              "sensor_side":side,"sensor_count":side*side,
              "phase_dx":int(dx[k]),"phase_dy":int(dy[k]),
              "D0":float(d0[k]),"Dmax":float(dmax[k]),
              "absolute_excess":float(max(dmax[k]-d0[k],0.0)),
              "amplification_ratio":float(dmax[k]/max(d0[k],1e-30)),
              "initial_threshold_crossing":bool(d0[k]>EPS),
              "maximum_threshold_crossing":bool(dmax[k]>EPS),
              "sample_count":len(ta)
            })
    return rows

def run():
    rows=[]
    for nu in E21C.NU_VALUES:
      for seed in E21C.SEEDS:
       for level in E21C.PERTURBATION_LEVELS:
        a,b,meta=E21C.make_pair(nu,seed,level)
        rows.extend(evaluate_pair_initial_gap(a,b,meta))
    if len(rows)!=4536 or len({r["pair_id"] for r in rows})!=24:
        raise RuntimeError("supplement cardinality mismatch")
    summaries={}
    for count in (16,64,256):
        subset=[r for r in rows if r["sensor_count"]==count]
        summaries[str(count)]={}
        for key in ("D0","Dmax","absolute_excess","amplification_ratio"):
            vals=[r[key] for r in subset]
            summaries[str(count)][key]={"min":float(min(vals)),
              "median":float(np.median(vals)),"max":float(max(vals))}
        summaries[str(count)]["initial_threshold_crossings"]={
          "count":sum(r["initial_threshold_crossing"] for r in subset),"total":len(subset)}
        summaries[str(count)]["maximum_threshold_crossings"]={
          "count":sum(r["maximum_threshold_crossing"] for r in subset),"total":len(subset)}
        origin=[r for r in subset if r["phase_dx"]==0 and r["phase_dy"]==0]
        summaries[str(count)]["origin_initial_gap_max"]=float(max(r["D0"] for r in origin))
    return {"experiment":"RIPS-E21-E-initial-gap-supplement",
      "status":"EXPLORATORY_POST_OUTCOME_SUPPLEMENT",
      "source":"RIPS-E21-E complete integer phase enumeration",
      "outcome_count":len(rows),"summaries":summaries,"rows":rows,
      "interpretation_boundary":"Dmax includes t=0. For shifted phases, threshold crossing can be present initially and is not evidence of future separation from initially indistinguishable states. Phase rows are repeated observations, not independent pairs."}

def main():
    result=run()
    out=ROOT/"results"/"raw"; out.mkdir(parents=True,exist_ok=True)
    payload=json.dumps(result,indent=2,sort_keys=True)+"\n"
    path=out/"RIPS-E21-E-initial-gap-supplement.json"
    path.write_text(payload,encoding="utf-8")
    digest=hashlib.sha256(payload.encode()).hexdigest()
    path.with_suffix(".json.sha256").write_text(f"{digest}  {path.name}\n",encoding="utf-8")
    fields=list(result["rows"][0])
    with (out/"RIPS-E21-E-initial-gap-supplement.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader(); writer.writerows(result["rows"])
    print(json.dumps({"experiment":result["experiment"],"outcomes":result["outcome_count"],
      "summaries":result["summaries"],"sha256":digest},indent=2))

if __name__=="__main__": main()
