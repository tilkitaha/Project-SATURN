"""Offline Sentinel-1A precise orbit comparison and synthetic stress replay."""
from datetime import datetime
import json
from pathlib import Path
import numpy as np

from planner import OMEGA, orbit, choose
from rtn_screen import EPOCH, frame, screen

DATA = Path(__file__).with_name("s1a.txt")
FROZEN = (-.02, .02)


def inertial(state, seconds):
    """Fixed pole, constant spin, inertial and terrestrial axes aligned at t=0."""
    r, v = state[:3], state[3:]
    c, s = np.cos(OMEGA*seconds), np.sin(OMEGA*seconds)
    rotation = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    return np.r_[rotation @ r, rotation @ (v + np.cross([0, 0, OMEGA], r))]


def arcs(text):
    rows = [line.split() for line in text.splitlines()]
    if len(rows) != 24 or any(len(row) != 7 for row in rows):
        raise ValueError("incomplete Sentinel excerpt")
    origin = datetime(2020, 5, 11, 0, 0, 2)
    times = [(datetime.fromisoformat(row[0])-origin).total_seconds() for row in rows]
    epochs = np.arange(4)[:, None] * 21600 + [0, EPOCH]
    if not np.array_equal(times, (epochs[..., None] + [-10, 0, 10]).ravel()):
        raise ValueError("unexpected UTC sampling")
    raw = np.array([row[1:] for row in rows], dtype=float)
    if not np.isfinite(raw).all():
        raise ValueError("nonfinite state")
    return np.array([inertial(y, t) for y, t in zip(raw, times)]).reshape(4, 2, 3, 6)


def residuals(data, density):
    errors = []
    for start, end in data:
        pred = orbit(start[1], EPOCH, density=density)(EPOCH)
        # Both inertial differences projected in the same instantaneous frame.
        errors.append(((end[1]-pred).reshape(2, 3) @ frame(pred).T).ravel())
    return np.array(errors)


def experiment():
    data = arcs(DATA.read_text())
    errors = {str(d): residuals(data, d) for d in (0, .5, 1, 2)}
    nominal = errors["1"]
    cases = []
    for offset, dv in enumerate(FROZEN):
        case = {}
        for label, deltas in (("position", nominal[:, :3]), ("paired", nominal)):
            rows = screen(deltas, offset=offset)
            best = choose(rows)
            case[label] = dict(frozen=next(r for r in rows if r["dv"] == dv),
                               selected_dv=None if best is None else best["dv"],
                               min_lower_m={str(r["dv"]): min(c[0] for c in r["checks"])
                                            for r in rows})
        cases.append(case)
    return dict(rtn_by_density={k: v.tolist() for k, v in errors.items()}, cases=cases)


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2, allow_nan=False))
