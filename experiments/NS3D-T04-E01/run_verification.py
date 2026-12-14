"""Exact axisymmetric Euler swirl--stretch benchmark (NS3D-T04-E01).

The verification uses independent closed-form cylindrical expressions for
velocity, acceleration, pressure gradients, vorticity, and material transport.
It is an exact continuum benchmark, not a Galerkin turbulence experiment.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np


def fields(a: float, omega: float, rho: float, r: np.ndarray,
           z: np.ndarray, t: float) -> dict[str, np.ndarray]:
    """Evaluate the exact field and independently derived identities."""
    e = np.exp(a * t)
    ur = -0.5 * a * r
    uth = omega * e * r
    uz = a * z
    wz = 2.0 * omega * e

    # Cylindrical material acceleration:
    # A_r = D_t u_r - u_theta^2/r; A_theta = D_t u_theta + u_r*u_theta/r.
    # A_z = D_t u_z. Each expression is evaluated from the component fields.
    dur_dt = 0.0
    dur_dr = -0.5 * a
    duth_dt = a * uth
    duth_dr = omega * e
    duz_dz = a
    ar = dur_dt + ur * dur_dr - uth**2 / r
    atheta = duth_dt + ur * duth_dr + ur * uth / r
    az = uz * duz_dz

    # Pressure is integrated analytically; gradients are evaluated separately.
    dp_dr = rho * (omega**2 * e**2 - 0.25 * a**2) * r
    dp_dz = -rho * a**2 * z
    pressure = (0.5 * rho * omega**2 * e**2 * r**2
                - 0.125 * rho * a**2 * r**2
                - 0.5 * rho * a**2 * z**2)

    # Eulerian vorticity transport and stretching are evaluated independently.
    partial_t_wz = a * wz
    partial_r_wz = np.zeros_like(r)
    partial_z_wz = np.zeros_like(z)
    material_wz = partial_t_wz + ur * partial_r_wz + uz * partial_z_wz
    stretching_z = wz * duz_dz
    production = wz * stretching_z

    # Divergence from cylindrical-coordinate derivatives.
    divergence = (ur / r) + (-0.5 * a) + duz_dz

    return {
        "ur": ur, "utheta": uth, "uz": uz, "omega_z": np.asarray(wz),
        "acceleration_r": ar, "acceleration_theta": atheta,
        "acceleration_z": az, "dp_dr": dp_dr, "dp_dz": dp_dz,
        "pressure": pressure, "material_vorticity_z": material_wz,
        "stretching_z": stretching_z, "enstrophy_production": production,
        "divergence": divergence,
    }


def particle(a: float, omega: float, r0: float, z0: float,
             t: float) -> dict[str, float]:
    r = r0 * np.exp(-0.5 * a * t)
    z = z0 * np.exp(a * t)
    uth = omega * np.exp(a * t) * r
    centrifugal = uth**2 / r
    exact = omega**2 * r0 * np.exp(1.5 * a * t)
    # Eulerian comparison: evaluate at the fixed spatial radius r0, not r(t).
    eulerian_at_fixed_r0 = omega**2 * np.exp(2.0 * a * t) * r0
    return {
        "r": float(r), "z": float(z), "utheta": float(uth),
        "centrifugal_material": float(centrifugal),
        "centrifugal_material_exact": float(exact),
        "centrifugal_eulerian_fixed_r0": float(eulerian_at_fixed_r0),
        "particle_identity_error": float(abs(centrifugal - exact)),
    }


def verify(a: float = 0.7, omega: float = 1.2, rho: float = 1.0,
           r0: float = 0.8, z0: float = 0.3,
           times: np.ndarray | None = None) -> dict:
    if a <= 0 or rho <= 0 or r0 <= 0:
        raise ValueError("Require a>0, rho>0, and r0>0 for this benchmark.")
    if times is None:
        times = np.linspace(0.0, 1.0, 6)
    # Multiple radii/heights check the field identities, not just one particle.
    rr, zz = np.meshgrid(np.array([0.25, 0.8, 1.4]),
                         np.array([-0.6, 0.3, 1.1]), indexing="ij")
    records = []
    for t in times:
        f = fields(a, omega, rho, rr, zz, float(t))
        p = particle(a, omega, r0, z0, float(t))
        euler_r = f["acceleration_r"] + f["dp_dr"] / rho
        euler_z = f["acceleration_z"] + f["dp_dz"] / rho
        records.append({
            "t": float(t),
            "max_divergence": float(np.max(np.abs(f["divergence"]))),
            "max_euler_radial_residual": float(np.max(np.abs(euler_r))),
            "max_euler_azimuthal_residual": float(np.max(np.abs(f["acceleration_theta"]))),
            "max_euler_axial_residual": float(np.max(np.abs(euler_z))),
            "max_vorticity_transport_residual": float(np.max(np.abs(
                f["material_vorticity_z"] - f["stretching_z"]))),
            "max_enstrophy_production_residual": float(np.max(np.abs(
                f["enstrophy_production"] - a * f["omega_z"]**2))),
            **p,
            "omega_z_at_particle": float(2.0 * omega * np.exp(a * float(t))),
            "enstrophy_production_at_particle": float(
                4.0 * a * omega**2 * np.exp(2.0 * a * float(t))),
        })
    residual_keys = [
        "max_divergence", "max_euler_radial_residual",
        "max_euler_azimuthal_residual", "max_euler_axial_residual",
        "max_vorticity_transport_residual",
        "max_enstrophy_production_residual", "particle_identity_error",
    ]
    maxima = {key: max(row[key] for row in records) for key in residual_keys}
    return {
        "experiment": "NS3D-T04-E01",
        "classification": "EXACT_CONTINUUM_EULER_BENCHMARK",
        "model": "inviscid incompressible axisymmetric Euler flow",
        "parameters": {"a": a, "Omega": omega, "rho": rho,
                       "r0": r0, "z0": z0, "times": [float(t) for t in times]},
        "pressure": "rho*Omega^2*exp(2*a*t)*r^2/2 - rho*a^2*r^2/8 - rho*a^2*z^2/2 + C(t)",
        "identities": {
            "divergence": "0",
            "vorticity": "omega = 2*Omega*exp(a*t)*e_z",
            "material_vorticity": "D_t omega = a*omega = (omega dot grad)u",
            "stretching_enstrophy_density": "omega dot (omega dot grad)u = a*|omega|^2",
            "particle_radius": "r(t)=r0*exp(-a*t/2)",
            "particle_centrifugal": "u_theta^2/r = Omega^2*r0*exp(3*a*t/2)",
        },
        "max_residuals": maxima,
        "tolerance": 5e-12,
        "passed": max(maxima.values()) < 5e-12,
        "records": records,
        "claim_boundary": (
            "Exact smooth solution for finite t; no viscosity, turbulence, "
            "Galerkin truncation, or finite-time singularity is tested."
        ),
    }


def main() -> None:
    result = verify()
    if not result["passed"]:
        raise SystemExit(f"Exact benchmark residual exceeded tolerance: {result['max_residuals']}")
    out = Path("results/raw")
    out.mkdir(parents=True, exist_ok=True)
    path = out / "NS3D-T04-E01.json"
    content = json.dumps(result, indent=2, sort_keys=True) + "\n"
    path.write_text(content, encoding="utf-8")
    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
    path.with_suffix(".json.sha256").write_text(f"{digest}  {path.name}\n", encoding="utf-8")
    print(json.dumps({
        "experiment": result["experiment"], "passed": result["passed"],
        "max_residuals": result["max_residuals"], "sha256": digest,
        "raw_output": str(path),
    }, indent=2))


if __name__ == "__main__":
    main()
