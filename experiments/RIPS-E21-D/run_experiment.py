"""RIPS-E21-D spatial-structure and sampling-aliasing audit."""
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
RESOLUTIONS={4:16,8:64,16:256}
EXPECTED={
 16:{"min":0.03339,"max":0.09567,"median":0.05731},
 64:{"min":0.03907,"max":0.09621,"median":0.06314},
 256:{"min":0.03976,"max":0.09411,"median":0.06329},
}
RECON_TOL=5e-4
KX,KY=np.meshgrid(np.fft.fftfreq(N,d=1/N),np.fft.fftfreq(N,d=1/N),indexing="ij")

def spectral_split(delta,m):
    """Split a real physical field into grid-resolved and unresolved rectangles."""
    z=np.fft.fft2(delta)
    mask=(np.abs(KX)<m/2)&(np.abs(KY)<m/2)
    low=np.fft.ifft2(z*mask).real
    high=np.fft.ifft2(z*(~mask)).real
    full_energy=float(np.mean(delta**2))
    high_energy=float(np.mean(high**2))
    return low,high,high_energy/max(full_energy,1e-30)

def rms(x):
    return float(np.sqrt(np.mean(np.asarray(x,dtype=float)**2)))

def evaluate_pair(a,b,meta):
    ta,tb=E21C.integrate_pair(a,b,meta["nu"],E21C.BASELINE_DT,E21C.BASELINE_SAMPLE_INTERVAL)
    if len(ta)!=81 or len(tb)!=81:
        raise RuntimeError("unexpected trajectory sample count")
    base=float(meta["base_rms"])
    rows=[]
    for m,count in RESOLUTIONS.items():
        sensors=E21C.sensor_points(count)
        maxima={k:(-1.0,None) for k in (
            "full_grid_rms_normalized","sensor_rms_normalized",
            "sensor_to_full_rms_ratio","highpass_sampled_rms_normalized",
            "unresolved_spectral_energy_fraction")}
        at_sensor_peak=None
        for (time,za),(_,zb) in zip(ta,tb):
            delta=np.fft.ifft2(za-zb).real
            full=rms(delta)
            sampled=np.asarray([delta[i,j] for i,j in sensors])
            sensor=rms(sampled)
            low,high,fraction=spectral_split(delta,m)
            high_sample=np.asarray([high[i,j] for i,j in sensors])
            low_sample=np.asarray([low[i,j] for i,j in sensors])
            values={
              "full_grid_rms_normalized":full/max(base,1e-30),
              "sensor_rms_normalized":sensor/max(base,1e-30),
              "sensor_to_full_rms_ratio":sensor/max(full,1e-30),
              "highpass_sampled_rms_normalized":rms(high_sample)/max(base,1e-30),
              "unresolved_spectral_energy_fraction":fraction,
            }
            sensor_normalized=sensor/max(base,1e-30)
            if sensor_normalized>maxima["sensor_rms_normalized"][0]:
                at_sensor_peak={
                  "time":float(time),
                  "lowpass_sampled_rms_normalized":rms(low_sample)/max(base,1e-30),
                  "highpass_sampled_rms_normalized":rms(high_sample)/max(base,1e-30),
                  "sensor_sampled_rms_normalized":sensor_normalized,
                }
            for key,value in values.items():
                if value>maxima[key][0]: maxima[key]=(value,float(time))
        row={"pair_id":meta["pair_id"],"nu":meta["nu"],"seed":meta["seed"],
             "perturbation_level":meta["perturbation_level"],"sensor_count":count,
             "grid_side":m,"sample_count":len(ta)}
        for key,(value,time) in maxima.items():
            row[key]=value
            row[key+"_time"]=time
        row["decomposition_at_sensor_peak"]=at_sensor_peak
        row["classification"]="DIAGNOSTIC_ONLY_E21C_CLASSIFICATION_UNCHANGED"
        rows.append(row)
    return rows

def run():
    rows=[]
    for nu in E21C.NU_VALUES:
      for seed in E21C.SEEDS:
       for level in E21C.PERTURBATION_LEVELS:
        a,b,meta=E21C.make_pair(nu,seed,level)
        rows.extend(evaluate_pair(a,b,meta))
    if len(rows)!=72 or len({r["pair_id"] for r in rows})!=24:
        raise RuntimeError("E21-C reconstruction cardinality mismatch")
    reconstruction={}
    for count in RESOLUTIONS.values():
        vals=[r["sensor_rms_normalized"] for r in rows if r["sensor_count"]==count]
        # The primary endpoint is the maximum sensor RMS over time, already recorded above.
        stats={"min":min(vals),"max":max(vals),"median":float(np.median(vals))}
        reconstruction[str(count)]=stats
        if not all(abs(stats[k]-EXPECTED[count][k])<=RECON_TOL for k in stats):
            raise RuntimeError(f"E21-C reconstruction envelope failed for {count}: {stats}")
    summaries={}
    for count in RESOLUTIONS.values():
        subset=[r for r in rows if r["sensor_count"]==count]
        summaries[str(count)]={}
        for key in ("full_grid_rms_normalized","sensor_to_full_rms_ratio",
                    "highpass_sampled_rms_normalized","unresolved_spectral_energy_fraction"):
            values=[r[key] for r in subset]
            summaries[str(count)][key]={
              "median":float(np.median(values)),"min":float(min(values)),"max":float(max(values))}
    return {
      "experiment":"RIPS-E21-D",
      "classification":"FINITE_DIMENSIONAL_SPATIAL_AND_ALIASING_DIAGNOSTIC",
      "source_experiment":"RIPS-E21-C",
      "source_commit":"891daa6367100bcfd648a578908bd5c01249fbcf",
      "source_artifact_sha256":"74ac154f92ce6aa5a8acd16e12f9e9da6dfe17380d0d32df8d9300dad81e6129",
      "source_json_sha256":"4a3e460bce801afacb598106a32ab75afd3374abcbd28d4d80836768c1483569",
      "source_baseline_csv_sha256":"531fde9aa63658a8166cb44accf3b2d73ab4a8afd073492b34a3fb441d9e619f",
      "configuration":{"N":N,"horizon":E21C.HORIZON,"dt":E21C.BASELINE_DT,
        "sample_interval":E21C.BASELINE_SAMPLE_INTERVAL,"pair_count":24,
        "outcome_count":72,"sensor_counts":[16,64,256],"resolved_mode_rule":"abs(kx)<m/2 and abs(ky)<m/2"},
      "reconstruction_tolerance":RECON_TOL,
      "reconstruction_summary":reconstruction,
      "diagnostic_summary":summaries,
      "rows":rows,
      "interpretation_boundary":"Finite-grid diagnostics for the E21-C pair family only. High-pass sampled contribution is diagnostic and is not an additive decomposition of total sensor RMS. No all-pairs, continuum, universal sampling, or 3D conclusion.",
      "provenance":{"git_commit":os.environ.get("GITHUB_SHA","local-unrecorded"),
        "python":platform.python_version(),"numpy":np.__version__}
    }

def main():
    result=run()
    out=ROOT/"results"/"raw"; out.mkdir(parents=True,exist_ok=True)
    payload=json.dumps(result,indent=2,sort_keys=True)+"\n"
    path=out/"RIPS-E21-D.json"; path.write_text(payload,encoding="utf-8")
    digest=hashlib.sha256(payload.encode()).hexdigest()
    path.with_suffix(".json.sha256").write_text(f"{digest}  {path.name}\n",encoding="utf-8")
    (out/"RIPS-E21-D-ci-run.txt").write_text(os.environ.get("GITHUB_RUN_ID","local-unrecorded")+"\n")
    fields=list(dict.fromkeys(k for row in result["rows"] for k in row if k!="decomposition_at_sensor_peak"))
    with (out/"RIPS-E21-D-pair-resolution.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader()
        for row in result["rows"]:
            writer.writerow({k:v for k,v in row.items() if k in fields})
    print(json.dumps({"experiment":result["experiment"],"pairs":24,"outcomes":72,
      "reconstruction":result["reconstruction_summary"],"sha256":digest},indent=2))

if __name__=="__main__": main()
