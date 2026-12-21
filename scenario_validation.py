"""Synthetic scenario diversity and independent fixed-step trajectory comparison.

Not a flight-safety model. All encounters are artificial.
"""
import json
import numpy as np
from planner import MU, R, LIMIT, orbit, burn, crossing, evaluate, choose, rhs

CANDIDATES = (0., .02, -.02, .04, -.04, .08, -.08)
# Fixed before running: inclination, crossing times, crossing angles.
CASES = (
    ("inclined", 51.6, 2153.27, 7521.13, .8, 1.4),
    ("polar", 87., 3619.43, 6243.87, 1.65, .6),
    ("retrograde", 120., 1684.93, 9321.57, .5, 2.0),
    ("late_warning", 35., 5.37, 8171.71, 1.0, 1.2),
)


def scenario(case):
    name, inclination, first, second, angle1, angle2 = case
    r = R + 400000.
    speed = np.sqrt(MU / r)
    i = np.deg2rad(inclination)
    y = np.array([r, 0., 0., 0., speed*np.cos(i), speed*np.sin(i)])
    objects = {
        "primary": crossing(orbit(y), first, angle1),
        "secondary": crossing(orbit(burn(y, .02)), second, angle2),
    }
    return y, objects


def rk4_chords(y, objects, grid=CANDIDATES, duration=10800., dt=1.):
    """Separate numerical integration using the same simplified force law.

    chord minima are approximate; subtract conditional 30*dt**2/8 margin.
    The margin excludes integration and model errors.
    """
    if dt <= 0 or duration <= 0 or duration % dt:
        raise ValueError("invalid step")
    x = np.array([burn(y, d) for d in grid]+list(objects.values())).T
    n = len(grid)
    best = np.full((n, len(objects)), np.inf)
    def f(z):
        return np.asarray(rhs(0, z))
    def rel(z):
        return z[:3,:n,None] - z[:3,None,n:]
    for _ in range(int(duration/dt)):
        k1 = f(x)
        k2 = f(x + dt*k1/2)
        k3 = f(x + dt*k2/2)
        k4 = f(x + dt*k3)
        new = x + dt*(k1 + 2*k2 + 2*k3 + k4)/6
        p = rel(x)
        d = rel(new)-p
        fraction = np.clip(-np.sum(p*d,axis=0)/np.maximum(np.sum(d*d,axis=0),1e-30),0,1)
        best = np.minimum(best, np.linalg.norm(p+d*fraction,axis=0))
        x = new
    return best


def experiment():
    report = []
    for case in CASES:
        y, objects = scenario(case)
        rows = evaluate(y, objects, grid=CANDIDATES, tol=.02)
        reference = rk4_chords(y, objects)
        checks = np.array([[r["checks"][k][1] for k in objects] for r in rows])
        # Finer RK4 run tests numerical sensitivity, not physical accuracy.
        finer = rk4_chords(y, objects, dt=.5)
        omit = evaluate(y, {"primary": objects["primary"]}, grid=CANDIDATES, tol=.02)
        full = choose(rows)
        incomplete = choose(omit)
        report.append({
            "scenario": case[0], "inclination_deg": case[1],
            "crossing_times_s": list(case[2:4]),
            "candidate_dv_m_s": list(CANDIDATES),
            "nominal_rows": rows,
            "selected_dv": None if full is None else full["dv"],
            "primary_only_selected_dv": None if incomplete is None else incomplete["dv"],
            "omitted_secondary_separation_m": None if incomplete is None else
                rows[CANDIDATES.index(incomplete["dv"])]["checks"]["secondary"][1],
            "max_dop853_rk4_1s_delta_m": float(np.max(np.abs(checks-reference))),
            "max_dop853_rk4_half_s_delta_m": float(np.max(np.abs(checks-finer))),
            "max_rk4_step_delta_m": float(np.max(np.abs(reference-finer))),
            "rk4_half_s_conditional_chord_margin_m": 30*.5**2/8,
        })
    return report


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2, allow_nan=False))
