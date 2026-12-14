"""RIPS-E21-E complete periodic sensor-grid phase-shift audit."""
from __future__ import annotations
import csv, hashlib, importlib.util, json, os, platform
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/"experiments"/"RIPS-E21-C"/"run_experiment.py"
SPEC=importlib.util.spec_from_file_location("rips_e21c_source",SOURCE)
E21C=importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(E21C)
N=E21C.N
GRID_SIDES=(4,8,16)
EXPECTED_ZERO_PHASE={16:0.05731,64:0.06314,256:0.06329}
ZERO_PHASE_TOL=5e-4
INITIAL_ZERO_TOL=1e-10

def phase_layout(m,ox,oy):
    if m not in GRID_SIDES: raise ValueError(f"unsupported grid side: {m}")
    step=N//m
    if N%m: raise RuntimeError("grid side must divide N")
    if not (0<=ox<step and 0<=oy<step):
        raise ValueError("phase offset must lie in the fundamental spacing cell")
    xs=(ox+np.arange(m)*step)%N
    ys=(oy+np.arange(m)*step)%N
    return tuple((int(i),int(j)) for i in xs for j in ys)

def all_phases(m):
    step=N//m
    return [(ox,oy) for ox in range(step) for oy in range(step)]

def rms(x):
    x=np.asarray(x,dtype=float)
    return float(np.sqrt(np.mean(x*x)))

def evaluate_pair(a,b,meta):
    ta,tb=E21C.integrate_pair(a,b,meta["nu"],E21C.BASELINE_DT,E21C.BASELINE_SAMPLE_INTERVAL)
    if len(ta)!=81 or len(tb)!=81:
        raise RuntimeError("expected exactly 81 paired trajectory samples")
    if any(abs(x[0]-y[0])>1e-12 for x,y in zip(ta,tb)):
        raise RuntimeError("paired trajectory sample times differ")
    base=max(float(meta["base_rms"]),1e-30)
    rows=[]
    for m in GRID_SIDES:
        for ox,oy in all_phases(m):
            sensors=phase_layout(m,ox,oy)
            gaps=[]
            for (time,za),(_,zb) in zip(ta,tb):
                delta=np.fft.ifft2(za-zb).real
                gaps.append((float(time),rms([delta[i,j] for i,j in sensors])/base))
            initial=gaps[0][1]
            peak_time,peak=max(gaps,key=lambda item:item[1])
            growth_time,growth=max(((t,max(v-initial,0.0)) for t,v in gaps),key=lambda item:item[1])
            rows.append({
                "pair_id":meta["pair_id"],"nu":meta["nu"],"seed":meta["seed"],
                "perturbation_level":meta["perturbation_level"],
                "grid_side":m,"sensor_count":m*m,"spacing":N//m,
                "phase_x":ox,"phase_y":oy,"phase_is_unshifted":ox==0 and oy==0,
                "sample_count":len(gaps),"initial_sensor_gap":initial,
                "max_sensor_gap":peak,"time_of_max_sensor_gap":peak_time,
                "max_positive_growth_from_initial":growth,
                "time_of_max_positive_growth":growth_time,
            })
    return rows

def summarize(rows):
    summaries={}
    for m in GRID_SIDES:
        count=m*m
        subset=[r for r in rows if r["sensor_count"]==count]
        by_pair={}
        for pair_id in sorted({r["pair_id"] for r in subset}):
            p=[r for r in subset if r["pair_id"]==pair_id]
            values=[r["max_sensor_gap"] for r in p]
            initials=[r["initial_sensor_gap"] for r in p]
            growth=[r["max_positive_growth_from_initial"] for r in p]
            lo=min(p,key=lambda r:r["max_sensor_gap"])
            hi=max(p,key=lambda r:r["max_sensor_gap"])
            zero=next(r for r in p if r["phase_is_unshifted"])
            by_pair[pair_id]={
                "phase_count":len(p),
                "phase_gap_min":min(values),"phase_gap_median":float(np.median(values)),
                "phase_gap_max":max(values),"phase_gap_range":max(values)-min(values),
                "phase_min_offset":[lo["phase_x"],lo["phase_y"]],
                "phase_max_offset":[hi["phase_x"],hi["phase_y"]],
                "median_initial_gap":float(np.median(initials)),
                "median_max_positive_growth":float(np.median(growth)),
                "unshifted_initial_gap":zero["initial_sensor_gap"],
                "unshifted_max_gap":zero["max_sensor_gap"],
                "unshifted_positive_growth":zero["max_positive_growth_from_initial"],
                "unshifted_minus_phase_median":zero["max_sensor_gap"]-float(np.median(values)),
            }
        phase_values=[r["max_sensor_gap"] for r in subset]
        ranges=[v["phase_gap_range"] for v in by_pair.values()]
        summaries[str(count)]={
            "phase_layout_count":len(all_phases(m)),
            "pair_count":len(by_pair),
            "phase_gap_across_all_pairs":{"min":min(phase_values),"median":float(np.median(phase_values)),"max":max(phase_values)},
            "within_pair_phase_range":{"median":float(np.median(ranges)),"min":min(ranges),"max":max(ranges)},
            "median_initial_gap_across_pair_phase_rows":float(np.median([r["initial_sensor_gap"] for r in subset])),
            "median_positive_growth_across_pair_phase_rows":float(np.median([r["max_positive_growth_from_initial"] for r in subset])),
            "by_pair":by_pair,
        }
    return summaries

def run():
    rows=[]
    for nu in E21C.NU_VALUES:
      for seed in E21C.SEEDS:
       for level in E21C.PERTURBATION_LEVELS:
        a,b,meta=E21C.make_pair(nu,seed,level)
        rows.extend(evaluate_pair(a,b,meta))
    expected_phases=sum((N//m)**2 for m in GRID_SIDES)
    if len(rows)!=24*expected_phases:
        raise RuntimeError(f"phase outcome cardinality mismatch: {len(rows)}")
    if len({r["pair_id"] for r in rows})!=24:
        raise RuntimeError("expected exactly 24 unique E21-C pairs")
    for m in GRID_SIDES:
        count=m*m
        subset=[r for r in rows if r["sensor_count"]==count]
        if len(subset)!=24*(N//m)**2:
            raise RuntimeError(f"wrong phase cardinality for {count} sensors")
        for pair_id in {r["pair_id"] for r in subset}:
            p=[r for r in subset if r["pair_id"]==pair_id]
            if len(p)!=(N//m)**2 or len({(r["phase_x"],r["phase_y"]) for r in p})!=len(p):
                raise RuntimeError("phase sweep has missing or duplicate placements")
            zero=next(r for r in p if r["phase_is_unshifted"])
            if zero["initial_sensor_gap"]>INITIAL_ZERO_TOL:
                raise RuntimeError("unshifted initial observation mismatch exceeds E21-C tolerance")
    summaries=summarize(rows)
    zero_phase_checks={}
    for count,expected in EXPECTED_ZERO_PHASE.items():
        zeros=[r["max_sensor_gap"] for r in rows if r["sensor_count"]==count and r["phase_is_unshifted"]]
        stats={"min":min(zeros),"max":max(zeros),"median":float(np.median(zeros))}
        if abs(stats["median"]-expected)>ZERO_PHASE_TOL:
            raise RuntimeError(f"E21-C zero-phase reconstruction mismatch at {count}: {stats}")
        zero_phase_checks[str(count)]=stats
    return {
      "experiment":"RIPS-E21-E",
      "classification":"FINITE_DIMENSIONAL_OBSERVATION_PLACEMENT_ROBUSTNESS_AUDIT",
      "source_experiment":"RIPS-E21-C",
      "source_commit":"891daa6367100bcfd648a578908bd5c01249fbcf",
      "source_e21d_commit":"818e3a07784b1beb253e17eaeca0a9a535470079",
      "configuration":{
        "N":N,"horizon":E21C.HORIZON,"dt":E21C.BASELINE_DT,
        "sample_interval":E21C.BASELINE_SAMPLE_INTERVAL,"sample_count":81,
        "pair_count":24,"grid_sides":list(GRID_SIDES),
        "phase_layouts_per_pair":expected_phases,
        "pair_phase_outcome_count":len(rows),
        "phase_rule":"all integer periodic translations in [0,N/m-1]^2",
        "phase_layout_counts_by_sensor_count":{"16":144,"64":36,"256":9},
        "epsilon_sensor_reference_only":E21C.EPSILON_SENSOR,
      },
      "zero_phase_reconstruction_tolerance":ZERO_PHASE_TOL,
      "zero_phase_reconstruction":zero_phase_checks,
      "summaries":summaries,
      "rows":rows,
      "interpretation_boundary":"Translated layouts generally have nonzero initial observation mismatch. This is an observation-placement robustness audit, not a translated-grid predictive-sufficiency fibre test. Finite-dimensional finite-horizon results only.",
      "provenance":{"git_commit":os.environ.get("GITHUB_SHA","local-unrecorded"),
        "python":platform.python_version(),"numpy":np.__version__},
    }

def main():
    result=run()
    out=ROOT/"results"/"raw"; out.mkdir(parents=True,exist_ok=True)
    payload=json.dumps(result,indent=2,sort_keys=True)+"\n"
    path=out/"RIPS-E21-E.json"; path.write_text(payload,encoding="utf-8")
    digest=hashlib.sha256(payload.encode()).hexdigest()
    path.with_suffix(".json.sha256").write_text(f"{digest}  {path.name}\n",encoding="utf-8")
    (out/"RIPS-E21-E-ci-run.txt").write_text(os.environ.get("GITHUB_RUN_ID","local-unrecorded")+"\n")
    fields=[k for k in result["rows"][0]]
    with (out/"RIPS-E21-E-phase-results.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader(); writer.writerows(result["rows"])
    print(json.dumps({"experiment":result["experiment"],"pairs":24,
      "phase_layouts_per_pair":result["configuration"]["phase_layouts_per_pair"],
      "outcomes":len(result["rows"]),"zero_phase":zero_phase_checks if False else result["zero_phase_reconstruction"],
      "sha256":digest},indent=2))

if __name__=="__main__": main()
