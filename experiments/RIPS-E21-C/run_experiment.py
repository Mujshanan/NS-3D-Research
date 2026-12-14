"""RIPS-E21-C nested-observation resolution experiment."""
from __future__ import annotations
import csv, hashlib, importlib.util, json, os, platform
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
E20_PATH = ROOT / "experiments" / "NS2D-T03-E20" / "run_experiment.py"
SPEC = importlib.util.spec_from_file_location("ns2d_t03_e20_e21c", E20_PATH)
E20 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(E20)

N = E20.N
NU_VALUES = (0.10, 0.05)
SEEDS = (111, 222, 333, 444, 555, 666)
PERTURBATION_LEVELS = (0.10, 0.20)
HORIZON = 0.8
EPSILON_SENSOR = 0.01
SENSOR_TOL = 1e-10
BASELINE_DT, BASELINE_SAMPLE_INTERVAL = 0.005, 0.01
REFINED_DT, REFINED_SAMPLE_INTERVAL = 0.0025, 0.005
RESOLUTIONS = {
    16: (0, 12, 24, 36),
    64: (0, 6, 12, 18, 24, 30, 36, 42),
    256: tuple(range(0, 48, 3)),
}

def real_fourier_basis():
    x = 2*np.pi*np.arange(N)/N
    xx, yy = np.meshgrid(x, x, indexing="ij")
    fields = []
    for kx in range(-N//3+1, N//3):
        for ky in range(-N//3+1, N//3):
            if kx == 0 and ky == 0:
                continue
            if not (kx > 0 or (kx == 0 and ky > 0)):
                continue
            phase = kx*xx + ky*yy
            fields.extend((np.cos(phase), np.sin(phase)))
    return np.asarray(fields, dtype=float)

BASIS = real_fourier_basis()
BASIS_FLAT = BASIS.reshape(BASIS.shape[0], -1)

def sensor_points(sensor_count):
    if sensor_count not in RESOLUTIONS:
        raise ValueError(f"unsupported sensor count: {sensor_count}")
    indices = RESOLUTIONS[sensor_count]
    return tuple((i, j) for i in indices for j in indices)

def observation_matrix(sensors):
    flat = np.asarray([i*N+j for i,j in sensors], dtype=int)
    return BASIS_FLAT[:, flat].T

def nullspace_data(sensors):
    _, singular, vh = np.linalg.svd(observation_matrix(sensors), full_matrices=False)
    rank = int(np.sum(singular > singular[0]*1e-12))
    return vh[:rank], rank, singular

def sample_field(field, sensors):
    return np.asarray([field[i,j] for i,j in sensors], dtype=float)

def make_nullspace_perturbation(seed, target_rms, rowspace, dense_sensors):
    rng = np.random.default_rng(seed)
    coeff = rng.standard_normal(BASIS.shape[0])
    coeff -= rowspace.T @ (rowspace @ coeff)
    field = (coeff @ BASIS_FLAT).reshape(N,N)
    rms = float(np.sqrt(np.mean(field**2)))
    if rms <= 1e-12:
        raise RuntimeError("degenerate 256-sensor-null perturbation")
    field *= target_rms/rms
    residual = sample_field(field, dense_sensors)
    if float(np.max(np.abs(residual))) > SENSOR_TOL*max(target_rms,1.0):
        raise RuntimeError("dense observation nullspace residual exceeded tolerance")
    return field

def make_pair(nu, seed, level):
    dense_sensors = sensor_points(256)
    rowspace, rank, singular = nullspace_data(dense_sensors)
    rng = np.random.default_rng(seed)
    common = np.fft.fft2(rng.standard_normal((N,N))) * E20.low_mask(4)
    y = 2*np.pi*np.arange(N)/N
    laminar = np.fft.fft2(-E20.FORCE/nu*np.cos(y)[None,:]*np.ones((N,1)))
    base = E20.DEALIAS*(common+laminar)
    base[E20.ZERO] = 0.0
    base_rms = E20.spectral_norm(base)
    target_rms = level*base_rms
    p = make_nullspace_perturbation(seed+100_003,target_rms,rowspace,dense_sensors)
    q = make_nullspace_perturbation(seed+200_003,target_rms,rowspace,dense_sensors)
    a = E20.DEALIAS*(base+np.fft.fft2(p))
    b = E20.DEALIAS*(base+np.fft.fft2(q))
    a[E20.ZERO] = b[E20.ZERO] = 0.0
    checks = {}
    fa, fb = np.fft.ifft2(a).real, np.fft.ifft2(b).real
    for count in (16,64,256):
        sensors = sensor_points(count)
        mismatch = float(np.sqrt(np.mean((sample_field(fa,sensors)-sample_field(fb,sensors))**2))
                         / max(base_rms,1e-12))
        checks[str(count)] = mismatch
        if mismatch > SENSOR_TOL:
            raise RuntimeError(f"initial mismatch for {count} sensors: {mismatch}")
    residual = max(float(np.max(np.abs(sample_field(p,dense_sensors)))),
                   float(np.max(np.abs(sample_field(q,dense_sensors))))) / max(target_rms,1e-12)
    return a,b,{
        "pair_id":f"nu{nu:.3f}_seed{seed}_alpha{level:.2f}",
        "nu":nu,"seed":seed,"perturbation_level":level,"base_rms":base_rms,
        "initial_state_gap_normalized":E20.spectral_norm(a-b)/max(base_rms,1e-12),
        "initial_sensor_mismatch_by_count":checks,
        "dense_nullspace_relative_residual":residual,
        "sensor_matrix_rank":rank,"sensor_matrix_nullity":int(BASIS.shape[0]-rank),
        "sensor_matrix_sigma_min":float(singular[-1]),
    }

def integrate_pair(a0,b0,nu,dt,sample_interval):
    old_dt,old_every = E20.DT,E20.SAMPLE_EVERY
    every = int(round(sample_interval/dt))
    if every < 1 or abs(every*dt-sample_interval)>1e-12:
        raise ValueError("sample interval must be an integer multiple of dt")
    E20.DT,E20.SAMPLE_EVERY = dt,every
    try:
        ta = E20.integrate(a0.copy(),nu,HORIZON)
        tb = E20.integrate(b0.copy(),nu,HORIZON)
    finally:
        E20.DT,E20.SAMPLE_EVERY = old_dt,old_every
    if len(ta)!=len(tb) or any(abs(x[0]-y[0])>1e-12 for x,y in zip(ta,tb)):
        raise RuntimeError("paired trajectory sample times differ")
    return ta,tb

def evaluate_trajectory(meta,ta,tb,dt,sample_interval):
    rows=[]
    base_rms=meta["base_rms"]
    for count in (16,64,256):
        sensors=sensor_points(count)
        rms_gaps=[]; point_gaps=[]
        for (_,za),(_,zb) in zip(ta,tb):
            delta=sample_field(np.fft.ifft2(za).real,sensors)-sample_field(np.fft.ifft2(zb).real,sensors)
            rms_gaps.append(float(np.sqrt(np.mean(delta**2))/max(base_rms,1e-12)))
            point_gaps.append(float(np.max(np.abs(delta))/max(base_rms,1e-12)))
        endpoint=max(rms_gaps)
        rows.append({
            "pair_id":meta["pair_id"],"nu":meta["nu"],"seed":meta["seed"],
            "perturbation_level":meta["perturbation_level"],"sensor_count":count,
            "dt":dt,"sample_interval":sample_interval,"D_sensor":endpoint,
            "max_pointwise_sensor_gap_normalized":max(point_gaps),
            "sampled_violation":bool(endpoint>EPSILON_SENSOR),
            "classification":"FINITE_DIMENSIONAL_SAMPLED_PAIR_OUTCOME",
            "sample_count":len(ta),
        })
    return rows

def run():
    baseline=[]; refined=[]; pair_meta=[]
    for nu in NU_VALUES:
        for seed in SEEDS:
            for level in PERTURBATION_LEVELS:
                a,b,meta=make_pair(nu,seed,level)
                pair_meta.append(meta)
                ta,tb=integrate_pair(a,b,nu,BASELINE_DT,BASELINE_SAMPLE_INTERVAL)
                baseline.extend(evaluate_trajectory(meta,ta,tb,BASELINE_DT,BASELINE_SAMPLE_INTERVAL))
                if seed==111:
                    tra,trb=integrate_pair(a,b,nu,REFINED_DT,REFINED_SAMPLE_INTERVAL)
                    refined.extend(evaluate_trajectory(meta,tra,trb,REFINED_DT,REFINED_SAMPLE_INTERVAL))
    if len(pair_meta)!=24 or len(baseline)!=72 or len(refined)!=12:
        raise RuntimeError("preregistered pair/outcome count contract failed")
    changes=[]
    for row in baseline:
        if row["sensor_count"] not in (16,64): continue
        next_count=64 if row["sensor_count"]==16 else 256
        other=next(r for r in baseline if r["pair_id"]==row["pair_id"] and r["sensor_count"]==next_count)
        changes.append({
            "pair_id":row["pair_id"],"from_sensor_count":row["sensor_count"],
            "to_sensor_count":next_count,"D_sensor_from":row["D_sensor"],
            "D_sensor_to":other["D_sensor"],"absolute_change":other["D_sensor"]-row["D_sensor"],
            "relative_change":(other["D_sensor"]-row["D_sensor"])/max(abs(row["D_sensor"]),1e-12),
        })
    refinement=[]
    for row in refined:
        old=next(r for r in baseline if r["pair_id"]==row["pair_id"] and r["sensor_count"]==row["sensor_count"])
        refinement.append({
            "pair_id":row["pair_id"],"sensor_count":row["sensor_count"],
            "D_sensor_baseline":old["D_sensor"],"D_sensor_refined":row["D_sensor"],
            "relative_change":abs(row["D_sensor"]-old["D_sensor"])/max(abs(old["D_sensor"]),1e-12),
            "classification_changed":row["sampled_violation"]!=old["sampled_violation"],
        })
    counts={str(n):sum(r["sampled_violation"] for r in baseline if r["sensor_count"]==n) for n in (16,64,256)}
    ids={str(n):[r["pair_id"] for r in baseline if r["sensor_count"]==n and r["sampled_violation"]] for n in (16,64,256)}
    return {
        "experiment":"RIPS-E21-C",
        "classification":"FINITE_DIMENSIONAL_PREREGISTERED_RESOLUTION_STUDY",
        "protocol":"docs/RIPS-E21-C-preregistered-resolution-protocol.md",
        "model":"forced 2D periodic vorticity Fourier-Galerkin; N=48; strict rectangular 2/3 dealiasing; RK4",
        "configuration":{
            "N":N,"viscosities":list(NU_VALUES),"seeds":list(SEEDS),
            "perturbation_levels":list(PERTURBATION_LEVELS),"horizon":HORIZON,
            "sensor_indices_per_coordinate":{str(k):list(v) for k,v in RESOLUTIONS.items()},
            "epsilon_sensor":EPSILON_SENSOR,"baseline_dt":BASELINE_DT,
            "baseline_sample_interval":BASELINE_SAMPLE_INTERVAL,"refined_dt":REFINED_DT,
            "refined_sample_interval":REFINED_SAMPLE_INTERVAL,
            "real_fourier_basis_dimension":int(BASIS.shape[0]),
            "sensor_nullspace_rank_tolerance":1e-12,
            "initial_sensor_mismatch_tolerance":SENSOR_TOL,"forcing_amplitude":E20.FORCE,
        },
        "pair_count":len(pair_meta),"pair_metadata":pair_meta,
        "baseline_outcome_count":len(baseline),"baseline_rows":baseline,
        "refined_pair_count":4,"refined_outcome_count":len(refined),"refined_rows":refined,
        "paired_resolution_changes":changes,"refinement_comparisons":refinement,
        "analysis":{
            "violation_counts_by_sensor_count":counts,"violation_pair_ids_by_sensor_count":ids,
            "interpretation":"Finite-horizon sampled outcomes for the declared pair family, operators, metric and tolerance. Sampled passes do not certify the all-pairs fibre supremum.",
            "monotonicity_note":"No strict monotonicity of normalized discrete sample RMS is assumed or inferred from nested grids.",
        },
        "provenance":{
            "git_commit":os.environ.get("GITHUB_SHA","local-unrecorded"),
            "python":platform.python_version(),"numpy":np.__version__,
        },
        "claim_boundary":"No continuum predictive-sufficiency theorem, global-attractor result, 3D regularity, or blow-up conclusion follows.",
    }

def main():
    result=run()
    out=ROOT/"results"/"raw"; out.mkdir(parents=True,exist_ok=True)
    path=out/"RIPS-E21-C.json"
    payload=json.dumps(result,indent=2,sort_keys=True)+"\n"
    path.write_text(payload,encoding="utf-8")
    digest=hashlib.sha256(payload.encode()).hexdigest()
    (out/"RIPS-E21-C-ci-run.txt").write_text(
        os.environ.get("GITHUB_RUN_ID","local-unrecorded")+"\n", encoding="utf-8"
    )
    path.with_suffix(".json.sha256").write_text(f"{digest}  {path.name}\n",encoding="utf-8")
    for label,rows in (("baseline",result["baseline_rows"]),("refined",result["refined_rows"])):
        fields=list(dict.fromkeys(k for row in rows for k in row))
        with (out/f"RIPS-E21-C-{label}.csv").open("w",newline="",encoding="utf-8") as stream:
            writer=csv.DictWriter(stream,fieldnames=fields); writer.writeheader(); writer.writerows(rows)
    print(json.dumps({
        "experiment":result["experiment"],"pairs":result["pair_count"],
        "baseline_outcomes":result["baseline_outcome_count"],
        "refined_pairs":result["refined_pair_count"],"refined_outcomes":result["refined_outcome_count"],
        "violations":result["analysis"]["violation_counts_by_sensor_count"],
        "sha256":digest,"raw_output":str(path),
    },indent=2))

if __name__=="__main__": main()
