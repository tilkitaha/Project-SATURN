"""Offline GPS pair regression. Time in GPS seconds from 03:45, positions in m."""
from datetime import datetime, timedelta
import json
from pathlib import Path
import numpy as np
from numpy.polynomial import Polynomial
from planner import closest, orbit
from sentinel_check import inertial

DATA = Path(__file__).with_name("gps_pair.txt")
DT = 900
START = datetime(2017, 2, 14, 3, 45)


def read_pair(text):
    rows = [line.split() for line in text.splitlines()]
    if len(rows) != 20 or any(len(row) != 7 for row in rows):
        raise ValueError("incomplete pair")
    result = []
    for i, row in enumerate(rows):
        offset = (i-8)*DT
        if datetime.fromisoformat(row[0]) != START + timedelta(seconds=offset):
            raise ValueError("unexpected GPS epoch")
        xyz = np.asarray(row[1:], float).reshape(2, 3)*1000
        if not np.all((25e6 < np.linalg.norm(xyz, axis=1)) &
                      (np.linalg.norm(xyz, axis=1) < 28e6)):
            raise ValueError("invalid GPS position or units")
        result.append([inertial(np.r_[r, np.zeros(3)], offset)[:3] for r in xyz])
    return np.array(result)


def initialize(history):
    # Backward derivative of the interpolant at the last available sample.
    if history.shape not in ((9, 2, 3), (8, 2, 3)):
        raise ValueError("expected eight or nine past positions per satellite")
    n = len(history)
    x = np.arange(1-n, 1, dtype=float)
    weights = np.linalg.solve(np.vander(x, increasing=True).T, np.eye(n)[1])
    velocity = np.tensordot(weights, history-history[-1], axes=1)/DT
    return np.c_[history[-1], velocity]


def reference(data, radius, omit_center=False):
    """Independent range minimum of a local relative-position interpolant."""
    if radius not in (6, 7):
        raise ValueError("unsupported stencil")
    segment = data[12-radius:13+radius]
    x = np.arange(-radius, radius+1)
    delta = segment[:, 0] - segment[:, 1]
    if omit_center:
        x, delta = x[x != 0], delta[x != 0]
    polys = [Polynomial.fit(x, axis, len(x)-1) for axis in delta.T]
    squared = sum(p*p for p in polys)
    roots = squared.deriv().roots()
    candidates = [-4., 4.] + [z.real for z in roots if abs(z.imag) < 1e-9 and -4 < z.real < 4]
    t = min(candidates, key=squared)
    return dict(seconds=float((t+4)*DT), range_m=float(np.linalg.norm([p(t) for p in polys])))


def experiment():
    data = read_pair(DATA.read_text())
    ref = reference(data, 7)
    runs = []
    for n, step in ((9, 120), (9, 30), (8, 120)):
        states = initialize(data[9-n:9])
        tracks = [orbit(y, 8*DT, density=0., step=step) for y in states]
        low, high, t = closest(*tracks, end=8*DT, tol=.001)
        sampled = np.array([path(np.arange(1, 9)*DT)[:3].T for path in tracks])
        errors = np.linalg.norm(sampled-data[9:17].transpose(1, 0, 2), axis=-1)
        runs.append(dict(history=n, step_s=step, bracket_m=[low, high], seconds=t,
                         time_delta_s=t-ref["seconds"], range_delta_m=high-ref["range_m"],
                         max_position_delta_m=errors.max(axis=1).tolist()))
    ranges = np.linalg.norm(data[8:17, 0]-data[8:17, 1], axis=1)
    return dict(sample_min_m=float(ranges.min()), sample_seconds=int(ranges.argmin()*DT),
                without_center=reference(data, 7, True), reference15=ref, reference13=reference(data, 6), runs=runs)


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2, allow_nan=False))
