import importlib.util
from pathlib import Path

import numpy as np

SCRIPT = (Path(__file__).resolve().parents[1] / "experiments" /
          "NS3D-T04-E01" / "run_verification.py")
SPEC = importlib.util.spec_from_file_location("ns3d_t04_e01", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


def test_exact_euler_benchmark_all_residuals_close():
    result = MODULE.verify()
    assert result["classification"] == "EXACT_CONTINUUM_EULER_BENCHMARK"
    assert result["passed"]
    assert max(result["max_residuals"].values()) < 5e-12


def test_pressure_is_consistent_with_euler_acceleration():
    a, omega, rho, t = 0.7, 1.2, 1.0, 0.37
    r = np.array([[0.2, 0.8, 1.4]])
    z = np.array([[-0.5, 0.3, 1.1]])
    f = MODULE.fields(a, omega, rho, r, z, t)
    assert np.max(np.abs(f["acceleration_r"] + f["dp_dr"] / rho)) < 1e-12
    assert np.max(np.abs(f["acceleration_z"] + f["dp_dz"] / rho)) < 1e-12
    assert np.max(np.abs(f["acceleration_theta"])) < 1e-12


def test_vorticity_stretching_and_enstrophy_production():
    a, omega, t = 0.7, 1.2, 0.61
    r, z = np.array([0.3, 0.9]), np.array([-0.2, 0.7])
    f = MODULE.fields(a, omega, 1.0, r, z, t)
    expected_w = 2 * omega * np.exp(a * t)
    assert np.allclose(f["omega_z"], expected_w)
    assert np.allclose(f["material_vorticity_z"], a * expected_w)
    assert np.allclose(f["stretching_z"], a * expected_w)
    assert np.allclose(f["enstrophy_production"], a * expected_w**2)


def test_material_and_eulerian_radius_evaluations_are_distinct():
    p = MODULE.particle(0.7, 1.2, 0.8, 0.3, 0.9)
    assert abs(p["centrifugal_material"] -
               p["centrifugal_material_exact"]) < 1e-12
    assert not np.isclose(p["centrifugal_material"],
                          p["centrifugal_eulerian_same_radius"],
                          rtol=1e-6, atol=1e-12)


def test_particle_trajectory_matches_velocity_field():
    a, r0, z0, t = 0.7, 0.8, 0.3, 0.4
    p = MODULE.particle(a, 1.2, r0, z0, t)
    assert np.isclose(p["r"], r0 * np.exp(-0.5 * a * t))
    assert np.isclose(p["z"], z0 * np.exp(a * t))
