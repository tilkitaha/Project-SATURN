"""Offline sensitivity study. OEM discrepancies are not observed errors."""
import json
import numpy as np

from iss_validation import DATA, CD_AM, HORIZONS, windows
from planner import GRID, LIMIT, orbit, closest, choose, burn, fixture, fuel, crossing

LATER = DATA.with_name("iss_later.txt")
EPOCH = float(HORIZONS[-1])


def frame(state):
    """Rows project inertial vectors onto radial, transverse, normal axes."""
    r, v = np.asarray(state, dtype=float).reshape(2, 3)
    h = np.cross(r, v)
    if not np.isfinite([r, v, h]).all() or np.linalg.norm(h) == 0:
        raise ValueError("undefined orbital frame")
    radial = r / np.linalg.norm(r)
    normal = h / np.linalg.norm(h)
    return np.array([radial, np.cross(normal, radial), normal])


def offsets(arcs, density):
    result = []
    for arc in arcs:
        path = orbit(arc[0], EPOCH, density=density, area_cd_mass=CD_AM)
        result.append([frame(pred) @ (ref[:3] - pred[:3])
                       for pred, ref in zip(path(HORIZONS).T, arc[1:])])
    return np.array(result)


def shifted(state, delta, step, *, density=1.):
    """Map position or paired inertial position/velocity discrepancies at +2h to a consistent synthetic trajectory."""
    anchor = orbit(state, EPOCH, step=step, density=density)(EPOCH)
    delta = np.asarray(delta, dtype=float)
    if delta.shape not in ((3,), (6,)) or not np.isfinite(delta).all():
        raise ValueError("expected finite RTN position or state discrepancy")
    basis = frame(anchor)
    anchor[:delta.size] += (delta.reshape(-1, 3) @ basis).ravel()
    initial = orbit(anchor, -EPOCH, step=step, density=density)(-EPOCH)
    return orbit(initial, step=step, density=density)


def screen(deltas, grid=GRID, step=120., tol=.1, offset=False, *, density=1.):
    y, objects = fixture()
    # Offset the crossing by one grid increment to probe a nominal near miss.
    if offset:
        objects["secondary"] = crossing(orbit(burn(y, .03)), 8537.87, 1.1)
    primary = orbit(objects["primary"], step=step, density=density)
    tracks = [orbit(objects["secondary"], step=step, density=density)]
    tracks.extend(shifted(objects["secondary"], d, step, density=density) for d in deltas)
    rows = []
    for dv in grid:
        path = orbit(burn(y, dv), step=step, density=density)
        checks = [closest(path, target, tol=tol) for target in [primary, *tracks]]
        rows.append(dict(dv=dv, fuel_g=1000*fuel(dv), checks=checks,
                         passed=all(c[0] >= LIMIT for c in checks)))
    return rows


def experiment(step=120., tol=.1):
    early = windows(DATA.read_text())
    later = windows(LATER.read_text(), later=True)
    training = np.concatenate([offsets(early, d)[:, -1] for d in (.5, 1., 2.)])
    cases = [select(training, step, tol, offset) for offset in (False, True)]
    future = offsets(later, 1.)
    for offset, case in enumerate(cases):
        grid = list(dict.fromkeys(d for d in case["selected_dv"] if d is not None))
        case["later"] = screen(future[:, -1], grid, step, tol, offset)
    return dict(training_rtn_m=training.tolist(), later_rtn_m=future.tolist(), cases=cases)


def select(training, step, tol, offset):
    rows = screen(training, step=step, tol=tol, offset=offset)
    base = choose([dict(r, passed=all(c[0] >= LIMIT for c in r["checks"][:2]))
                   for r in rows])
    robust = choose(rows)
    selected = [r["dv"] if r else None for r in (base, robust)]
    return dict(selected_dv=selected, design=rows)


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2, allow_nan=False))
