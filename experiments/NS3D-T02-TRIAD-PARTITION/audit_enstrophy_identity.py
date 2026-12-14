"""Independent instantaneous enstrophy identity audit for recovered NS-3D-02."""
from __future__ import annotations
import json, runpy
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
state = runpy.run_path(str(ROOT / "recovery" / "NS-3D-02-independent-triad-partition.py"))
inv, K, K2 = state["inv"], state["K"], state["K2"]
uh, wh, w, u = state["uh"], state["wh"], state["w"], state["u"]
nu, P_phys, D2 = 0.1, state["P_phys"], state["D2"]

grad_u = inv(1j * K[..., :, None] * uh[..., None, :]).real
grad_w = inv(1j * K[..., :, None] * wh[..., None, :]).real
lap_w = inv((-K2[..., None]) * wh).real
stretch = np.einsum("...j,...ji->...i", w, grad_u)
transport = np.einsum("...j,...ji->...i", u, grad_w)
rhs = stretch - transport + nu * lap_w

stretch_work = float(np.mean(np.sum(w * stretch, axis=-1)))
transport_work = float(np.mean(np.sum(w * transport, axis=-1)))
viscous_work = float(np.mean(np.sum(w * (nu * lap_w), axis=-1)))
dE_direct = float(np.mean(np.sum(w * rhs, axis=-1)))
dE_budget = P_phys - nu * D2
tol = 1e-9 * max(1.0, abs(dE_direct), abs(dE_budget))
residuals = {
 "stretch_minus_strain": abs(stretch_work-P_phys),
 "periodic_transport_work": abs(transport_work),
 "direct_minus_budget": abs(dE_direct-dE_budget),
 "viscous_minus_negative_nu_D2": abs(viscous_work+nu*D2),
}
assert all(v <= tol for v in residuals.values()), (residuals,tol)
record = {
 "experiment":"NS-3D-02",
 "audit":"independent_instantaneous_enstrophy_identity",
 "classification":"NEW_INDEPENDENT_EXECUTION_OF_RECOVERED_SOURCE",
 "configuration":{"N":24,"KMAX":3,"KC":1.5,"seed":20261205,"nu":nu},
 "terms":{"stretch_work":stretch_work,"transport_work":transport_work,
          "P_from_symmetric_strain":P_phys,"viscous_work":viscous_work,
          "direct_dE_dt_rhs":dE_direct,"P_minus_nu_D2":dE_budget,"D2":D2},
 "residuals":residuals,"tolerance":tol,"passed":True,
 "scope":"Instantaneous spatial identity for one band-limited snapshot; no evolution or time-integrated conditional budget is tested."
}
print("INSTANTANEOUS ENSTROPHY IDENTITY")
for k,v in record["terms"].items(): print(f"{k} = {v:.17g}")
for k,v in residuals.items(): print(f"{k} = {v:.17g}")
print(f"tolerance = {tol:.17g}")
print("PASS: periodic instantaneous enstrophy identity")
out=ROOT/"results"/"raw"/"NS-3D-02-enstrophy-identity.json"
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(record,indent=2,sort_keys=True)+"\n",encoding="utf-8")
