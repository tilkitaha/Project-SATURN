"""Offline cross-date replay, keeping precise and restituted products separate."""
from datetime import datetime
import json
from pathlib import Path
import numpy as np

from planner import LIMIT, fuel
from sentinel_check import inertial, residuals, FROZEN
from rtn_screen import screen

DATA = Path(__file__).with_name("s1a_replay.txt")
STARTS = ("2020-05-11T02:30:02", "2020-05-11T22:30:02",
          "2023-08-23T12:32:09.035127", "2023-08-23T15:10:23.657814")
PRODUCTS = ("POEORB", "POEORB", "RESORB", "RESORB")
SCALES = (.98, 1., 1.02)
DENSITIES = (.5, 1., 2.)


def read_arcs(text):
    rows = [line.split() for line in text.splitlines()]
    if len(rows) != 24 or any(len(r) != 7 for r in rows):
        raise ValueError("invalid orbit excerpt")
    states = []
    for i, (stamp, *values) in enumerate(rows):
        t = (datetime.fromisoformat(stamp) - datetime.fromisoformat(STARTS[i//6])).total_seconds()
        if t != (i % 6 // 3)*7200 + (i % 3 - 1)*10:
            raise ValueError("unexpected UTC epoch")
        states.append(inertial(np.array(values, dtype=float), t))
    a = np.array(states).reshape(4, 2, 3, 6)
    fd = (a[:, :, 2, :3]-a[:, :, 0, :3])/20
    if not np.isfinite(a).all() or np.max(np.linalg.norm(fd-a[:, :, 1, 3:], axis=-1)) > .2:
        raise ValueError("inconsistent velocities")
    return a


def experiment(step=120., tol=.05):
    arcs = read_arcs(DATA.read_text())
    output = dict(starts=STARTS, products=PRODUCTS, scales=SCALES, runs=[])
    for density in DENSITIES:
        errors = residuals(arcs, density)
        cases = []
        for offset, frozen in enumerate(FROZEN):
            # Also replay the signed Kepler choice and the positive comparison candidate.
            choices = (frozen, -.034, .04)
            grid = [dv*s for dv in choices for s in SCALES]
            rows = screen(errors, grid, step, tol, offset, density=density)
            case = []
            for j, dv in enumerate(choices):
                checks = np.array([r["checks"] for r in rows[3*j:3*j+3]])
                # Columns: primary, nominal secondary, then each perturbed secondary.
                low = checks[:, :, 0]
                case.append(dict(dv=dv, nominal_g=1000*fuel(dv),
                                 lower_m=low.tolist(), passed=bool(np.all(low >= LIMIT)),
                                 failed_indices=np.argwhere(low < LIMIT).tolist()))
            cases.append(case)
        output["runs"].append(dict(density=density, rtn=errors.tolist(), cases=cases))
    return output


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2, allow_nan=False))
