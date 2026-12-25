"""Offline cross-check: circular inclined traffic and signed apsidal burns."""
from decimal import Decimal
import json
import numpy as np
from scipy.optimize import brentq

from planner import GRID, LIMIT, evaluate, choose, execution_sweep

GM = 398600441800000.
RADIUS = 6778137.
SPEED = np.sqrt(GM / RADIUS)
N = SPEED / RADIUS
STOP = 2600.
# Node time for the unperturbed vehicle, inclination, traffic arc offset (m).
TRAFFIC = {"primary": (2100.23, 1., 0.), "secondary": (2400.37, 1.1, -240.)}
INITIAL = np.array([RADIUS, 0., 0., 0., SPEED, 0.])


def circular(t, node, inclination, offset):
    a = N * node
    u = np.array([np.cos(a), np.sin(a), 0.])
    v = np.array([-np.sin(a)*np.cos(inclination),
                  np.cos(a)*np.cos(inclination), np.sin(inclination)])
    phase = N * (np.asarray(t) - node) + offset / RADIUS
    c, s = np.cos(phase)[..., None], np.sin(phase)[..., None]
    return np.concatenate((RADIUS*(c*u+s*v), SPEED*(-s*u+c*v)), axis=-1)


def kepler(t, dv):
    # Signed eccentricity keeps the initial apsis on +x for either burn sign.
    e = (1 + dv/SPEED)**2 - 1
    a = RADIUS / (1-e)
    mean = np.asarray(t) * np.sqrt(GM/a**3)
    anomaly = mean
    for _ in range(5):
        anomaly = mean + e*np.sin(anomaly)
    c, s = np.cos(anomaly), np.sin(anomaly)
    b = a*np.sqrt(1-e*e)
    rate = np.sqrt(GM/a**3) / (1-e*c)
    zero = np.zeros_like(c)
    return np.stack((a*(c-e), b*s, zero, -a*s*rate, b*c*rate, zero), axis=-1)


def minimum(dv, traffic, intervals=520):
    """Bracket negative-to-positive range rate crossings and check endpoints."""
    def relative(t):
        return kepler(t, dv) - circular(t, *traffic)

    def slope(t):
        z = relative(t)
        return np.sum(z[..., :3]*z[..., 3:], axis=-1)

    times = np.linspace(0, STOP, intervals+1)
    rates = slope(times)
    indices = np.flatnonzero((rates[:-1] <= 0) & (rates[1:] >= 0))
    candidates = [0., STOP] + [brentq(slope, times[i], times[i+1]) for i in indices]
    return min((float(np.linalg.norm(relative(t)[:3])), float(t)) for t in candidates)


def grams(dv):
    exponent = -Decimal(str(abs(dv))) / (Decimal('9.80665') * 220)
    return float(500000 * (1-exponent.exp()))


def compare(grid):
    objects = {k: circular(0., *v) for k, v in TRAFFIC.items()}
    rows = evaluate(INITIAL, objects, grid=grid,
                    duration=STOP, density=0., j2=0., tol=.01)
    errors, timing, fuel_errors, mismatches = [], [], [], []
    reference = []
    for row in rows:
        dv = row["dv"]
        fuel_errors.append(abs(row["fuel_g"] - grams(dv)))
        distances = []
        for name, traffic in TRAFFIC.items():
            distance, t = minimum(dv, traffic)
            low, high, when = row["checks"][name]
            distances.append(distance)
            errors.append(abs(high-distance))
            timing.append(abs(when-t))
            if (low >= LIMIT) != (distance >= LIMIT):
                mismatches.append([dv, name])
        if min(distances) >= LIMIT:
            reference.append(dv)
    selected = choose(rows)
    return dict(pairs=len(errors), max_range_delta_m=max(errors),
                max_time_delta_s=max(timing), max_fuel_delta_g=max(fuel_errors),
                mismatches=mismatches, reference_dv=min(reference, key=abs, default=None),
                selected=selected)


# Include the original grid and all cheaper millimetre-per-second candidates.
FINE = tuple(sorted(set(GRID).union(i/1000 for i in range(-39, 40)),
                    key=lambda d: (abs(d), -d)))
SCALES = (.98, 1., 1.02)


def experiment():
    objects = {k: circular(0., *v) for k, v in TRAFFIC.items()}
    rows = execution_sweep(INITIAL, objects, FINE, SCALES, duration=STOP,
                           density=0., j2=0., tol=.01)
    feasible, mismatches = [], []
    for row in rows:
        dv = row["dv"]
        minima = [min(minimum(dv*s, v)[0] for v in TRAFFIC.values()) for s in SCALES]
        if min(minima) >= LIMIT:
            feasible.append(dv)
        if [x >= LIMIT for x in minima] != [x >= LIMIT for x in row["lower_m"]]:
            mismatches.append(dv)
    fine = compare(FINE)
    nominal = next(row for row in rows if row["dv"] == fine["selected"]["dv"])
    return dict(coarse=compare(GRID), fine=fine, factors=SCALES,
                candidate_count=len(rows), nominal_replay=nominal,
                scaled_choice=choose(rows), scaled_reference=min(feasible, key=abs),
                scaled_mismatches=mismatches,
                positive_example={k: minimum(.04, v) for k, v in TRAFFIC.items()})


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2, allow_nan=False))
