"""Offline two-body escape threshold and fuel cross-check. Not flight guidance."""
import json
import numpy as np
from scipy.integrate import solve_ivp

MU = 398600441800000.0
RADIUS = 6778137.0
G0 = 9.80665
ISP = 220.0
MASS_KG = 500.0
ENERGY_TOL = 1e-6


def circular_speed(radius=RADIUS):
    if not np.isfinite(radius) or radius <= 0:
        raise ValueError("invalid radius")
    return float(np.sqrt(MU / radius))


def escape_dv(radius=RADIUS):
    return float((np.sqrt(2 * MU / radius) - np.sqrt(MU / radius)))


def state(dv, radius=RADIUS):
    if not np.isfinite(dv) or not np.isfinite(radius) or radius <= 0:
        raise ValueError("invalid state input")
    return np.array([radius, 0., 0., 0., circular_speed(radius) + dv, 0.])


def specific_energy(y):
    y = np.asarray(y, dtype=float)
    if y.shape != (6,) or not np.isfinite(y).all():
        raise ValueError("expected finite Cartesian state")
    return float(.5 * np.dot(y[3:], y[3:]) - MU / np.linalg.norm(y[:3]))


def rhs(t, y):
    r = np.linalg.norm(y[:3])
    if r == 0 or not np.isfinite(y).all():
        raise ValueError("singular state")
    return np.r_[y[3:], -MU * y[:3] / r**3]


def propagate(dv, duration=7200., method="DOP853", max_step=5.):
    if duration <= 0 or max_step <= 0 or method not in ("DOP853", "RK45"):
        raise ValueError("invalid propagation options")
    initial = state(dv)
    sol = solve_ivp(rhs, (0., duration), initial, method=method,
                    rtol=2e-12, atol=1e-8, max_step=max_step)
    if not sol.success:
        raise RuntimeError(sol.message)
    final = sol.y[:, -1]
    return dict(method=method, duration_s=duration, initial_energy=specific_energy(initial),
                final_energy=specific_energy(final), final_radius_m=float(np.linalg.norm(final[:3])),
                final_state=final.tolist(),
                escaped=bool(specific_energy(initial) >= -ENERGY_TOL))


def fuel_grams(dv, mass_kg=MASS_KG, isp_s=ISP):
    if not np.isfinite(dv) or dv < 0 or mass_kg <= 0 or isp_s <= 0:
        raise ValueError("invalid propulsion input")
    return float(1000 * mass_kg * (-np.expm1(-dv / (G0 * isp_s))))


def experiment():
    threshold = escape_dv()
    below, above = threshold - .01, threshold + .01
    cases = []
    for dv in (below, threshold, above):
        d = propagate(dv)
        r = propagate(dv, method="RK45")
        cases.append(dict(dv_m_s=dv, fuel_g=fuel_grams(dv), escaped=d["escaped"],
                          energy_j_kg=d["initial_energy"],
                          dop853_energy_error_j_kg=d["final_energy"]-d["initial_energy"],
                          rk45_energy_error_j_kg=r["final_energy"]-r["initial_energy"],
                          integrator_final_energy_delta_j_kg=r["final_energy"]-d["final_energy"]))
    return dict(radius_m=RADIUS, circular_speed_m_s=circular_speed(),
                threshold_dv_m_s=threshold, threshold_fuel_g=fuel_grams(threshold),
                cases=cases)


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2, allow_nan=False))
