"""RIPS-E21-E complete integer phase-shift audit for regular periodic sensor grids."""
from __future__ import annotations
import csv, hashlib, importlib.util, json, os, platform
from itertools import product
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/"experiments"/"RIPS-E21-C"/"run_experiment.py"
SPEC=importlib.util.spec_from_file_location("rips_e21c_source",SOURCE)
E21C=importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(E21C)
N=E21C.N
SIDES=(4,8,16)
EPSILON_SENSOR=E21C.EPSILON_SENSOR
RECON_TOL=5e-4
EXPECTED={
 16:{"min":0.03339,"max":0.09567,"median":0.05731},
 64:{"min":0.03907,"max":0.09621,"median":0.06314},
 256:{"min":0.03976,"max":0.09411,"median":0.06329},
}

def phase_layouts(side):
    if N%side: raise ValueError("sensor side must divide periodic grid dimension")
    step=N//side
    layouts=[]
    for dx,dy in product(range(step),repeat=2):
        x=(dx+np.arange(side)*step)%N
        y=(dy+np.arange(side)*step)%N
        layouts.append({"dx":int(dx),"dy":int(dy),
          "x_indices":x.astype(int),"y_indices":y.astype(int)})
    return layouts

def evaluate_pair(a,b,meta):
    ta,tb=E21C.integrate_pair(a,b,meta["nu"],E21C.BASELINE_DT,E21C.BASELINE_SAMPLE_INTERVAL)
    if len(ta)!=81 or len(tb)!=81: raise RuntimeError("unexpected E21-C trajectory sample count")
    base=max(float(meta["base_rms"]),1e-30)
    rows=[]
    for side in SIDES:
        layouts=phase_layouts(side)
        count=side*side
        dx=np.asarray([v["dx"] for v in layouts],dtype=int)
        dy=np.asarray([v["dy"] for v in layouts],dtype=int)
        ix=np.stack([v["x_indices"] for v in layouts])
        iy=np.stack([v["y_indices"] for v in layouts])
        max_rms=np.full(len(layouts),-1.0); max_point=np.full(len(layouts),-1.0)
        time_rms=np.zeros(len(layouts)); time_point=np.zeros(len(layouts))
        for (time,za),(_,zb) in zip(ta,tb):
            delta=np.fft.ifft2(za-zb).real
            sampled=delta[ix[:,:,None],iy[:,None,:]]
            rms=np.sqrt(np.mean(sampled**2,axis=(1,2)))/base
            point=np.max(np.abs(sampled),axis=(1,2))/base
            update=rms>max_rms; max_rms[update]=rms[update]; time_rms[update]=float(time)
            update_point=point>max_point; max_point[update_point]=point[update_point]; time_point[update_point]=float(time)
        for k in range(len(layouts)):
            endpoint=float(max_rms[k])
            rows.append({
              "pair_id":meta["pair_id"],"nu":meta["nu"],"seed":meta["seed"],
              "perturbation_level":meta["perturbation_level"],
              "sensor_side":side,"sensor_count":count,"phase_dx":int(dx[k]),"phase_dy":int(dy[k]),
              "D_sensor":endpoint,"D_sensor_time":float(time_rms[k]),
              "max_pointwise_sensor_gap_normalized":float(max_point[k]),
              "max_pointwise_time":float(time_point[k]),"sample_count":len(ta),
              "sampled_violation":bool(endpoint>EPSILON_SENSOR),
              "classification":"FINITE_DIMENSIONAL_PHASE_TRANSLATION_DIAGNOSTIC"})
    return rows

def summarize(rows):
    summaries={}
    for count in (16,64,256):
        side=int(round(count**0.5))
        subset=[r for r in rows if r["sensor_count"]==count]
        phase_stats=[]
        for dx,dy in product(range(N//side),repeat=2):
            vals=[r["D_sensor"] for r in subset if r["phase_dx"]==dx and r["phase_dy"]==dy]
            phase_stats.append({"dx":dx,"dy":dy,"pair_count":len(vals),
              "median":float(np.median(vals)),"min":float(min(vals)),"max":float(max(vals)),
              "violation_count":sum(v>EPSILON_SENSOR for v in vals)})
        pair_stats=[]
        for pair_id in sorted({r["pair_id"] for r in subset}):
            vals=[r["D_sensor"] for r in subset if r["pair_id"]==pair_id]
            pair_stats.append({"pair_id":pair_id,"phase_count":len(vals),
              "min":float(min(vals)),"median":float(np.median(vals)),"max":float(max(vals)),
              "max_to_min_ratio":float(max(vals)/max(min(vals),1e-30)),
              "violation_fraction":float(np.mean(np.asarray(vals)>EPSILON_SENSOR))})
        origin=[r for r in subset if r["phase_dx"]==0 and r["phase_dy"]==0]
        all_values=[r["D_sensor"] for r in subset]
        summaries[str(count)]={
          "phase_count":len(phase_stats),"pair_phase_outcome_count":len(subset),
          "pair_phase_endpoint_distribution":{"min":float(min(all_values)),
            "median":float(np.median(all_values)),"max":float(max(all_values)),
            "violation_count":sum(v>EPSILON_SENSOR for v in all_values),"total":len(all_values)},
          "phase_summaries":phase_stats,"pair_phase_summaries":pair_stats,
          "origin_summary":{"min":float(min(r["D_sensor"] for r in origin)),
            "median":float(np.median([r["D_sensor"] for r in origin])),
            "max":float(max(r["D_sensor"] for r in origin)),
            "violation_count":sum(r["sampled_violation"] for r in origin),"pair_count":len(origin)}}
    return summaries

def run():
    rows=[]
    for nu in E21C.NU_VALUES:
      for seed in E21C.SEEDS:
       for level in E21C.PERTURBATION_LEVELS:
        a,b,meta=E21C.make_pair(nu,seed,level)
        rows.extend(evaluate_pair(a,b,meta))
    if len(rows)!=24*(144+36+9) or len({r["pair_id"] for r in rows})!=24:
        raise RuntimeError("pair-phase cardinality contract failed")
    summaries=summarize(rows); origin={}
    for count in (16,64,256):
        vals=[r["D_sensor"] for r in rows if r["sensor_count"]==count and r["phase_dx"]==0 and r["phase_dy"]==0]
        stats={"min":float(min(vals)),"max":float(max(vals)),"median":float(np.median(vals))}
        origin[str(count)]=stats
        if len(vals)!=24 or not all(abs(stats[k]-EXPECTED[count][k])<=RECON_TOL for k in stats):
            raise RuntimeError(f"E21-C origin reconstruction failed for {count}: {stats}")
        if sum(v>EPSILON_SENSOR for v in vals)!=24:
            raise RuntimeError(f"E21-C origin violation count changed for {count}")
    expected_phase_counts={"16":144,"64":36,"256":9}
    for key,expected in expected_phase_counts.items():
        if summaries[key]["phase_count"]!=expected: raise RuntimeError("phase enumeration cardinality mismatch")
    return {
      "experiment":"RIPS-E21-E",
      "classification":"FINITE_DIMENSIONAL_COMPLETE_INTEGER_PHASE_TRANSLATION_DIAGNOSTIC",
      "source_experiment":"RIPS-E21-C","source_commit":"891daa6367100bcfd648a578908bd5c01249fbcf",
      "followup_context":"RIPS-E21-D","source_e21d_commit":"818e3a07784b1beb253e17eaeca0a9a535470079",
      "configuration":{"N":N,"horizon":E21C.HORIZON,"dt":E21C.BASELINE_DT,
        "sample_interval":E21C.BASELINE_SAMPLE_INTERVAL,"pair_count":24,
        "sensor_sides":list(SIDES),"sensor_counts":[16,64,256],
        "phase_counts":expected_phase_counts,"epsilon_sensor":EPSILON_SENSOR,
        "sample_count":81,"phase_enumeration":"all integer translations in [0,N/m-1]^2"},
      "outcome_count":len(rows),"origin_reconstruction":origin,"summaries":summaries,"rows":rows,
      "interpretation_boundary":"Complete integer phase enumeration for regular periodic lattices and the declared 24-pair family only. Pair-phase rows are repeated observations, not independent physical samples. No all-pairs, continuum, universal sampling, or 3D conclusion.",
      "provenance":{"git_commit":os.environ.get("GITHUB_SHA","local-unrecorded"),
        "python":platform.python_version(),"numpy":np.__version__}}

def main():
    result=run(); out=ROOT/"results"/"raw"; out.mkdir(parents=True,exist_ok=True)
    payload=json.dumps(result,indent=2,sort_keys=True)+"\n"
    path=out/"RIPS-E21-E.json"; path.write_text(payload,encoding="utf-8")
    digest=hashlib.sha256(payload.encode()).hexdigest()
    path.with_suffix(".json.sha256").write_text(f"{digest}  {path.name}\n",encoding="utf-8")
    (out/"RIPS-E21-E-ci-run.txt").write_text(os.environ.get("GITHUB_RUN_ID","local-unrecorded")+"\n")
    fields=list(result["rows"][0])
    with (out/"RIPS-E21-E-pair-phase.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader(); writer.writerows(result["rows"])
    print(json.dumps({"experiment":result["experiment"],"pairs":24,"outcomes":result["outcome_count"],
      "origin_reconstruction":result["origin_reconstruction"],
      "summaries":{k:v["pair_phase_endpoint_distribution"] for k,v in result["summaries"].items()},
      "sha256":digest},indent=2))

if __name__=="__main__": main()
