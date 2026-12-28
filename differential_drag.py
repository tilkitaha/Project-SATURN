"""Finite stress grid for simulated differential drag. No flight inputs."""
import json
from itertools import product
from math import isfinite

from planner import GRID, LIMIT, burn, choose, closest, fixture, fuel, orbit

FACTORS = (.5, 1., 2.)
SCALES = (.98, 1., 1.02)


def experiment(grid=GRID, factors=FACTORS, scales=SCALES, step=120., tol=.01):
    grid, factors, scales = map(tuple, (grid, factors, scales))
    if (not grid or not factors or not scales or
            not all(map(isfinite, grid + factors + scales + (step, tol))) or
            min(factors + scales + (step, tol)) <= 0):
        raise ValueError("invalid stress grid")
    initial, targets = fixture()
    tracks = {(name, f): orbit(state, density=f, step=step)
              for name, state in targets.items() for f in factors}
    rows = []
    for dv in grid:
        checks = {}
        for scale, own in product(scales, factors):
            path = orbit(burn(initial, dv * scale), density=own, step=step)
            for (name, other), target in tracks.items():
                checks[scale, own, name, other] = closest(path, target, tol=tol)

        def summarize(shared):
            # For fixed own track each pair depends on only one target.
            # Expand the Cartesian product for counts without reintegrating.
            cases = []
            for s, a, b, c in product(scales, factors, factors, factors):
                if shared and not a == b == c:
                    continue
                pair = {k: checks[s, a, k, f] for k, f in
                        (("primary", b), ("secondary", c))}
                key = min(pair, key=lambda k: pair[k][0])
                low, high, time = pair[key]
                cases.append(dict(scale=s, factors=[a,b,c], target=key,
                                  lower_m=low, upper_m=high, time_s=time))
            worst = min(cases, key=lambda r: r["lower_m"])
            return dict(total=len(cases), below=sum(r["upper_m"] < LIMIT for r in cases),
                        unresolved=sum(r["lower_m"] < LIMIT <= r["upper_m"] for r in cases),
                        passed=worst["lower_m"] >= LIMIT, worst=worst)

        rows.append(dict(dv=dv, fuel_g=1000*fuel(dv), shared=summarize(True),
                         separate=summarize(False)))

    selected = {}
    for mode in ("shared", "separate"):
        best = choose([dict(r, passed=r[mode]["passed"]) for r in rows])
        selected[mode] = best["dv"] if best else None
    return dict(factors=factors, scales=scales, step_s=step, tolerance_m=tol,
                selected=selected, rows=rows)


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2, allow_nan=False))
