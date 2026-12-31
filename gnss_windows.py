"""Blind multi-start replay on a pinned GNSS excerpt. Offline only."""
import json
from pathlib import Path
import numpy as np

from gnss_dense import HERE, IDS, PAIRS, initialize, inertial_positions, read_fixture
from planner import orbit

STARTS = (12, 24, 36)       # 19:00, 20:00, 21:00 GPST, fixed in advance
HISTORY = 9                  # 40 minutes of 5-minute positions
HORIZON = 12                 # one hour of future positions
STEP = 30


def replay(data, starts=STARTS, history=HISTORY, horizon=HORIZON, step=STEP):
    data = np.asarray(data, dtype=float)
    if data.ndim != 3 or data.shape[1:] != (4, 3) or not np.isfinite(data).all():
        raise ValueError("expected a pinned four-satellite fixture")
    if not starts or any(s < history - 1 or s + horizon >= len(data) for s in starts):
        raise ValueError("start must leave history and a complete future horizon")
    if history < 3 or horizon < 1 or step <= 0:
        raise ValueError("invalid replay geometry")
    inertial = inertial_positions(data)
    rows = []
    for start in starts:
        states = initialize(inertial[start-history+1:start+1], 300)
        seconds = np.arange(horizon + 1, dtype=float) * 300
        predicted = np.array([orbit(s, seconds[-1], density=0., step=step)(seconds).T
                              for s in states]).transpose(1, 0, 2)
        truth = inertial[start:start+horizon+1]
        errors = np.linalg.norm(truth - predicted[:, :, :3], axis=-1)
        pairs = []
        for a, b in PAIRS:
            pred_range = np.linalg.norm(predicted[:, a, :3] - predicted[:, b, :3], axis=1)
            true_range = np.linalg.norm(truth[:, a] - truth[:, b], axis=1)
            j = int(np.argmin(true_range))
            pairs.append(dict(pair=[IDS[a], IDS[b]], horizon_s=horizon*300,
                              sample_min_m=float(true_range[j]),
                              sample_min_offset_s=j*300,
                              max_sample_range_error_m=float(np.max(abs(pred_range-true_range))),
                              max_position_error_m=float(max(errors[1:, a].max(),
                                                             errors[1:, b].max()))))
        rows.append(dict(start_epoch=start, start_offset_s=(start-12)*300,
                         max_position_error_m=errors[1:].max(axis=0).tolist(), pairs=pairs))
    return dict(epochs=len(data), starts=list(starts), history_positions=history, horizon_s=horizon*300,
                integration_step_s=step, rows=rows)


if __name__ == "__main__":
    fixture = read_fixture((HERE / "gnss_code.txt").read_text(), 73)
    print(json.dumps(replay(fixture), indent=2, allow_nan=False))
