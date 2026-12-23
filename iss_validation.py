"""Offline forecast comparison with a historical ISS OEM, not observations."""
from datetime import datetime
import json
from pathlib import Path

import numpy as np

from planner import J2, orbit

DATA = Path(__file__).with_name("iss_oem.txt")
HORIZONS = np.array([1200, 3600, 7200])
# OEM header Cd, drag area (m²) and mass (kg).
CD_AM = 3.0 * 1980.39 / 459692.0
MODELS = {"central": (0., 0.), "j2": (J2, 0.), "half": (J2, .5),
          "nominal": (J2, 1.), "double": (J2, 2.)}


def windows(text, *, later=False):
    """Fixed UTC dates with no leap second. Earth-centred EME2000 km -> SI."""
    rows = [line.split() for line in text.splitlines()]
    if len(rows) != 12 or any(len(row) != 7 for row in rows):
        raise ValueError("expected three complete four-state arcs")
    origin = datetime(2022, 4, 27, 16)
    times = [(datetime.fromisoformat(r[0]) - origin).total_seconds() for r in rows]
    starts = (np.arange(1, 4) * 86400 + 3780 if later else np.arange(3) * 8400)
    expected = starts[:, None] + np.r_[0, HORIZONS]
    if not np.array_equal(times, expected.ravel()):
        raise ValueError("unexpected UTC epochs")
    states = np.array([r[1:] for r in rows], dtype=float) * 1000
    radii = np.linalg.norm(states[:, :3], axis=1)
    speeds = np.linalg.norm(states[:, 3:], axis=1)
    if not (np.isfinite(states).all() and np.all((6.7e6 < radii) & (radii < 6.9e6))
            and np.all((7400 < speeds) & (speeds < 7900))):
        raise ValueError("check ISS units and state")
    return states.reshape(3, 4, 6)


def evaluate(arcs):
    output = []
    for arc in arcs:
        forecasts = {}
        for name, (j2, density) in MODELS.items():
            path = orbit(arc[0], float(HORIZONS[-1]), density=density, j2=j2,
                         area_cd_mass=CD_AM)
            forecasts[name] = path(HORIZONS)[:3].T
        errors = {name: np.linalg.norm(pred - arc[1:, :3], axis=1).tolist()
                  for name, pred in forecasts.items()}
        spread = np.linalg.norm(forecasts["double"] - forecasts["half"], axis=1)
        output.append(dict(position_error_m=errors, density_endpoint_distance_m=spread.tolist()))
    return output


if __name__ == "__main__":
    print(json.dumps(dict(horizon_s=HORIZONS.tolist(), arcs=evaluate(windows(DATA.read_text()))),
                     indent=2, allow_nan=False))
