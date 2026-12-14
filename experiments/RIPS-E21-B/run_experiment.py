"""RIPS-E21-B confirmatory sparse-observation/coupling experiment."""
from __future__ import annotations
import hashlib, importlib.util, json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
E20_PATH = ROOT / "experiments" / "NS2D-T03-E20" / "run_experiment.py"
SPEC = importlib.util.spec_from_file_location("ns2d_t03_e20_e21b", E20_PATH)
E20 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(E20)

N = E20.N
NU_VALUES = (0.10, 0.05)
SEEDS = (101, 202, 303)
PERTURBATION_LEVELS = (0.10, 0.20)
HORIZON = 0.8
K_COUPLING = 8
EPSILON_SENSOR = 0.01
SENSOR_TOL = 1e-10
DENOM_EPS = 1e-12
LAYOUTS = {
    "baseline": ((1, 13, 25, 37), (3, 15, 27, 39)),
    "translated": ((5, 17, 29, 41), (7, 19, 31, 43)),
}

def real_fourier_basis():
    x = 2*np.pi*np.arange(N)/N
    y = 2*np.pi*np.arange(N)/N
    xx, yy = np.meshgrid(x, y, indexing="ij")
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
RADIAL = np.sqrt(E20.K2)
P8 = (RADIAL <= K_COUPLING) & E20.DEALIAS
P8[0, 0] = True

def layout_data(name):
    if name not in LAYOUTS:
        raise ValueError(f"unknown sensor layout: {name}")
    sx, sy = LAYOUTS[name]
    sensors = tuple((i, j) for i in sx for j in sy)
    flat = np.asarray([i*N+j for i,j in sensors], dtype=int)
    matrix = BASIS_FLAT[:, flat].T
    _, singular, vh = np.linalg.svd(matrix, full_matrices=False)
    rank = int(np.sum(singular > singular[0]*1e-12))
    return sensors, vh[:rank], rank, singular

def sensor_values(z_hat, sensors):
    field = np.fft.ifft2(z_hat).real
    return np.asarray([field[i,j] for i,j in sensors], dtype=float)

def nullspace_perturbation(seed, target_rms, rowspace, sensors):
    rng = np.random.default_rng(seed)
    coeff = rng.standard_normal(BASIS.shape[0])
    coeff -= rowspace.T @ (rowspace @ coeff)
    field = (coeff @ BASIS_FLAT).reshape(N,N)
    field -= np.mean(field)
    rms = float(np.sqrt(np.mean(field**2)))
    if rms <= 1e-12:
        raise RuntimeError("degenerate sensor-null perturbation")
    field *= target_rms/rms
    residual = sensor_values(np.fft.fft2(field), sensors)
    if float(np.max(np.abs(residual))) > SENSOR_TOL*max(target_rms,1.0):
        raise RuntimeError("sensor-null projection exceeded tolerance")
    return field

def make_pair(nu, seed, level, layout):
    sensors, rowspace, rank, singular = layout_data(layout)
    rng = np.random.default_rng(seed)
    common = np.fft.fft2(rng.standard_normal((N,N))) * E20.low_mask(4)
    y = 2*np.pi*np.arange(N)/N
    laminar = np.fft.fft2(-E20.FORCE/nu*np.cos(y)[None,:]*np.ones((N,1)))
    base = E20.DEALIAS*(common+laminar)
    base[E20.ZERO] = 0.0
    base_rms = E20.spectral_norm(base)
    target = level*base_rms
    p = nullspace_perturbation(seed+100_003,target,rowspace,sensors)
    q = nullspace_perturbation(seed+200_003,target,rowspace,sensors)
    a = E20.DEALIAS*(base+np.fft.fft2(p))
    b = E20.DEALIAS*(base+np.fft.fft2(q))
    a[E20.ZERO] = b[E20.ZERO] = 0.0
    gap = float(np.sqrt(np.mean((sensor_values(a,sensors)-sensor_values(b,sensors))**2))/max(base_rms,1e-12))
    state_gap = E20.spectral_norm(a-b)/max(base_rms,1e-12)
    if gap > SENSOR_TOL:
        raise RuntimeError(f"initial sensor mismatch: {gap}")
    return a,b,sensors,{
        "base_rms":base_rms,
        "initial_sensor_gap_normalized":gap,
        "initial_state_gap_normalized":state_gap,
        "sensor_matrix_rank":rank,
        "sensor_matrix_nullity":int(BASIS.shape[0]-rank),
        "sensor_matrix_sigma_min":float(singular[-1]),
    }

def nonlinear_tendency(z):
    ux,uy = E20.velocity_hat(z)
    ux_phys = np.fft.ifft2(ux).real
    uy_phys = np.fft.ifft2(uy).real
    ox = np.fft.ifft2(1j*E20.KX*z).real
    oy = np.fft.ifft2(1j*E20.KY*z).real
    adv = np.fft.fft2(ux_phys*ox+uy_phys*oy)
    out = E20.DEALIAS*(-adv)
    out[E20.ZERO] = 0.0
    return out

def coupling_metrics(z):
    retained = P8*z
    cross = P8*(nonlinear_tendency(z)-nonlinear_tendency(retained))
    retained_nonlinear = P8*nonlinear_tendency(z)
    norm = lambda a: float(np.sqrt(np.sum(np.abs(a)**2)/N**4))
    return norm(cross),norm(retained_nonlinear)

def member_diagnostics(trajectory,sensors):
    times=[]; sensor=[]; numer=[]; denom=[]; ens=[]
    for t,z in trajectory:
        times.append(t)
        sensor.append(sensor_values(z,sensors))
        cn,cd = coupling_metrics(z)
        numer.append(cn); denom.append(cd)
        ens.append(E20.observables(z)["enstrophy"])
    times=np.asarray(times); numer=np.asarray(numer); denom=np.asarray(denom)
    cinst=numer/(denom+DENOM_EPS)
    j8=float(np.trapezoid(numer,times)/(np.trapezoid(denom,times)+DENOM_EPS))
    return {"times":times,"sensor":sensor,"c8_max":float(np.max(cinst)),
            "j8":j8,"enstrophy":np.asarray(ens)}

def evaluate_pair(nu,seed,level,layout,dt=None,sample_every=None):
    old_dt,old_every=E20.DT,E20.SAMPLE_EVERY
    if dt is not None: E20.DT=dt
    if sample_every is not None: E20.SAMPLE_EVERY=sample_every
    try:
        a0,b0,sensors,initial=make_pair(nu,seed,level,layout)
        ta=E20.integrate(a0,nu,HORIZON)
        tb=E20.integrate(b0,nu,HORIZON)
        ma=member_diagnostics(ta,sensors); mb=member_diagnostics(tb,sensors)
        if not np.allclose(ma["times"],mb["times"],rtol=0,atol=1e-12):
            raise RuntimeError("paired trajectory sample times differ")
        sensor_gaps=[float(np.sqrt(np.mean((x-y)**2))/max(initial["base_rms"],1e-12))
                     for x,y in zip(ma["sensor"],mb["sensor"])]
        state_gaps=[E20.spectral_norm(x[1]-y[1])/max(initial["base_rms"],1e-12)
                    for x,y in zip(ta,tb)]
        ens_scale=max(0.5*(ma["enstrophy"][0]+mb["enstrophy"][0]),1e-10)
        ens_gap=np.abs(ma["enstrophy"]-mb["enstrophy"])/ens_scale
        return {
            "layout":layout,"nu":nu,"seed":seed,"perturbation_level":level,
            "dt":E20.DT,"sample_interval":E20.DT*E20.SAMPLE_EVERY,**initial,
            "max_full_state_gap_normalized":float(max(state_gaps)),
            "max_sensor_gap_normalized":float(max(sensor_gaps)),
            "max_relative_enstrophy_gap":float(np.max(ens_gap)),
            "final_full_state_gap_normalized":float(state_gaps[-1]),
            "final_sensor_gap_normalized":float(sensor_gaps[-1]),
            "c8_max_member_a":ma["c8_max"],"c8_max_member_b":mb["c8_max"],
            "c8_max_pair":max(ma["c8_max"],mb["c8_max"]),
            "j8_member_a":ma["j8"],"j8_member_b":mb["j8"],
            "j8_pair_max":max(ma["j8"],mb["j8"]),
            "sample_count":len(ma["times"]),
            "sample_times":[float(t) for t in ma["times"]],
            "sampled_violation":bool(max(sensor_gaps)>EPSILON_SENSOR),
            "classification":"FINITE_DIMENSIONAL_SAMPLED_PAIR_OUTCOME",
        }
    finally:
        E20.DT,E20.SAMPLE_EVERY=old_dt,old_every

def run():
    baseline=[]; refined=[]
    for layout in LAYOUTS:
        for nu in NU_VALUES:
            for level in PERTURBATION_LEVELS:
                for seed in SEEDS:
                    baseline.append(evaluate_pair(nu,seed,level,layout))
                    if seed==101:
                        refined.append(evaluate_pair(nu,seed,level,layout,dt=0.0025,sample_every=2))
    refinement_comparisons = []
    for refined_row in refined:
        baseline_row = next(
            row for row in baseline
            if row["layout"] == refined_row["layout"]
            and row["nu"] == refined_row["nu"]
            and row["seed"] == refined_row["seed"]
            and row["perturbation_level"] == refined_row["perturbation_level"]
        )
        refinement_comparisons.append({
            "layout": refined_row["layout"], "nu": refined_row["nu"],
            "seed": refined_row["seed"],
            "perturbation_level": refined_row["perturbation_level"],
            "D_sensor_baseline": baseline_row["max_sensor_gap_normalized"],
            "D_sensor_refined": refined_row["max_sensor_gap_normalized"],
            "D_sensor_relative_change": abs(
                refined_row["max_sensor_gap_normalized"] -
                baseline_row["max_sensor_gap_normalized"]
            ) / max(abs(baseline_row["max_sensor_gap_normalized"]), DENOM_EPS),
            "J8_baseline": baseline_row["j8_pair_max"],
            "J8_refined": refined_row["j8_pair_max"],
            "J8_relative_change": abs(
                refined_row["j8_pair_max"] - baseline_row["j8_pair_max"]
            ) / max(abs(baseline_row["j8_pair_max"]), DENOM_EPS),
        })
    association_by_layout = {}
    violation_ids_by_layout = {}
    for layout in LAYOUTS:
        subset = [row for row in baseline if row["layout"] == layout]
        dvals = np.asarray([row["max_sensor_gap_normalized"] for row in subset])
        jvals = np.asarray([row["j8_pair_max"] for row in subset])
        association_by_layout[layout] = {
            "pearson_r": float(np.corrcoef(jvals, dvals)[0, 1])
            if np.std(jvals) > 0 and np.std(dvals) > 0 else None,
            "n_pairs": len(subset),
            "interpretation": "descriptive exploratory association only",
        }
        violation_ids_by_layout[layout] = [
            {"nu": row["nu"], "seed": row["seed"],
             "perturbation_level": row["perturbation_level"]}
            for row in subset if row["sampled_violation"]
        ]
    return {
        "experiment":"RIPS-E21-B",
        "classification":"FINITE_DIMENSIONAL_CONFIRMATORY_SAMPLED_DIAGNOSTIC",
        "protocol":"docs/RIPS-E21-B-preregistered-coupling-protocol.md",
        "model":"forced 2D periodic vorticity Fourier-Galerkin; N=48; strict rectangular 2/3 dealiasing; RK4",
        "configuration":{
            "N":N,"viscosities":list(NU_VALUES),"horizon":HORIZON,
            "seeds":list(SEEDS),"perturbation_levels":list(PERTURBATION_LEVELS),
            "sensor_count":16,"K_coupling":K_COUPLING,"epsilon_sensor":EPSILON_SENSOR,
            "sensor_layouts":{k:{"x":list(v[0]),"y":list(v[1])} for k,v in LAYOUTS.items()},
            "baseline_dt":0.005,"baseline_sample_interval":0.01,
            "refined_dt":0.0025,"refined_sample_interval":0.005,
            "real_basis_dimension":int(BASIS.shape[0]),"forcing_amplitude":E20.FORCE,
            "coupling_definition":"P8[N(z)-N(P8 z)], N(z)=-FFT(u(z).grad(z))",
            "coupling_norm":"Parseval-normalized spectral L2",
        },
        "baseline_pair_count":len(baseline),"baseline_rows":baseline,
        "refined_pair_count":len(refined),"refined_rows":refined,
        "refinement_comparisons":refinement_comparisons,
        "analysis":{"violation_counts_by_layout":{
            layout:sum(r["sampled_violation"] for r in baseline if r["layout"]==layout)
            for layout in LAYOUTS},
            "violation_ids_by_layout":violation_ids_by_layout,
            "J8_vs_D_sensor_association":association_by_layout,
            "interpretation":"Sampled violations are pair-level finite-dimensional counterexamples for the declared operator, metric, horizon and tolerance. Sampled passes do not certify the all-pairs fibre supremum. J8 is diagnostic, not an error bound or causal proof."},
        "claim_boundary":"No continuum, global-attractor, posterior-calibration, 3D regularity, or blow-up conclusion follows.",
    }

def main():
    result=run()
    out=ROOT/"results"/"raw"; out.mkdir(parents=True,exist_ok=True)
    path=out/"RIPS-E21-B.json"
    payload=json.dumps(result,indent=2,sort_keys=True)+"\n"
    path.write_text(payload,encoding="utf-8")
    digest=hashlib.sha256(payload.encode()).hexdigest()
    path.with_suffix(".json.sha256").write_text(f"{digest}  {path.name}\n",encoding="utf-8")
    import csv
    for label,rows in (("baseline",result["baseline_rows"]),("refined",result["refined_rows"])):
        fields=list(dict.fromkeys(k for row in rows for k in row if k!="sample_times"))
        with (out/f"RIPS-E21-B-{label}.csv").open("w",newline="",encoding="utf-8") as f:
            writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader()
            writer.writerows({k:r.get(k) for k in fields} for r in rows)
    print(json.dumps({"experiment":result["experiment"],
        "baseline_pairs":result["baseline_pair_count"],"refined_pairs":result["refined_pair_count"],
        "violations":result["analysis"]["violation_counts_by_layout"],
        "sha256":digest,"raw_output":str(path)},indent=2))

if __name__=="__main__": main()
