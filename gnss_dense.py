"""Archived 5-minute GNSS product replay; offline only, not collision truth."""
from datetime import datetime, timedelta
from pathlib import Path
import hashlib
import json
import sys
import numpy as np
from numpy.polynomial import Polynomial
from planner import orbit, closest
from sentinel_check import inertial
from rtn_screen import frame

HERE = Path(__file__).parent
IDS = ("G01", "G02", "G03", "G05")
PAIRS = ((0, 1), (2, 3))
DT = 300
ORIGIN = datetime(2021, 4, 28, 18)
START = 12  # 19:00 GPST, fixed before examining range results
END = 48    # 22:00 GPST
SOURCES = {
    "CODE": ("COD0MGXFIN_20211180000_01D_05M_ORB.SP3", 73, 289,
             "6f43c30bffdc7314eaa9a9bb122a024fc87ba071e8cd19858a0459f2cc940391"),
    "GRGS": ("grg21553.sp3", 55, 288,
             "22a0576896ba0b12f91153cdaca5cd01b739c41bbae8aa787bf26cf39bdf18bd"),
}


def positions(values):
    xyz = np.asarray(values, float).reshape(4, 3)*1000
    if not np.isfinite(xyz).all() or not np.all(
            (25e6 < np.linalg.norm(xyz, axis=1)) &
            (np.linalg.norm(xyz, axis=1) < 28e6)):
        raise ValueError("invalid or missing GPS position")
    return xyz


def extract(raw, expected_count, header_count):
    """Strict parser for these pinned archived excerpts, not a general SP3 reader.
    Their inherited full-day headers do not describe the shortened bodies."""
    lines = raw.decode("ascii").splitlines()
    if (lines[0][:3] not in ("#cP", "#dP") or
            int(lines[0][32:39]) != header_count or lines[0][46:51] != "IGb14" or
            float(lines[1].split()[3]) != DT or
            not any(x.startswith("%c") and x.split()[3] == "GPS"
                    for x in lines if x.startswith("%c") and len(x.split()) > 3) or
            lines[-1] != "EOF"):
        raise ValueError("unexpected SP3 metadata")
    rows, records = [], None
    def flush():
        if records is not None:
            if set(records) != set(IDS):
                raise ValueError("missing satellite")
            row = [value for sat in IDS for value in records[sat]]
            positions(row)
            rows.append(row)
    for line in lines:
        if line.startswith("*"):
            flush()
            parts = line.split()[1:]
            y, m, d, h, minute = map(int, parts[:5])
            if float(parts[5]) != 0:
                raise ValueError("unexpected seconds")
            epoch = datetime(y, m, d, h, minute)
            if epoch != ORIGIN + timedelta(seconds=len(rows)*DT):
                raise ValueError("missing, duplicate or out-of-order epoch")
            records = {}
        elif line[:1] == "P" and line[1:4] in IDS:
            sat = line[1:4]
            if records is None or sat in records:
                raise ValueError("duplicate or misordered position")
            if len(line) < 46:
                raise ValueError("truncated position")
            records[sat] = [line[i:i+14].strip() for i in (4, 18, 32)]
    flush()
    if len(rows) != expected_count:
        raise ValueError("unexpected archive epoch count")
    return "".join((ORIGIN + timedelta(seconds=i*DT)).isoformat() +
                   " " + " ".join(row) + "\n" for i, row in enumerate(rows))


def read_fixture(text, count):
    rows = [line.split() for line in text.splitlines()]
    if len(rows) != count:
        raise ValueError("unexpected fixture count")
    data = []
    for i, row in enumerate(rows):
        if len(row) != 13 or datetime.fromisoformat(row[0]) != ORIGIN + timedelta(seconds=i*DT):
            raise ValueError("bad fixture epoch or columns")
        data.append(positions(row[1:]))
    return np.array(data)


def freeze(directory):
    for name, (filename, count, header, digest) in SOURCES.items():
        raw = (directory / filename).read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("archive hash mismatch: " + name)
        (HERE / ("gnss_"+name.lower()+".txt")).write_text(extract(raw, count, header))


def initialize(history, spacing):
    """History only; last position plus backward derivative in rotating-to-inertial axes."""
    n = len(history)
    if n < 3 or history.shape != (n, 4, 3) or not np.isfinite(history).all():
        raise ValueError("bad initialization")
    x = np.arange(1-n, 1, dtype=float)
    w = np.linalg.solve(np.vander(x, increasing=True).T, np.eye(n)[1])
    v = np.tensordot(w, history-history[-1], axes=1)/spacing
    return np.c_[history[-1], v]


def reference(data, pair, stride=1, stencil=9):
    """Minimize each local relative-position polynomial squared; ECEF ranges
    are rotation invariant. Includes both endpoints, not physical truth."""
    delta = (data[::stride, pair[0]]-data[::stride, pair[1]])
    if len(delta) < stencil or START % stride or END % stride or stencil < 3:
        raise ValueError("invalid interpolation")
    best = None
    for i in range(START//stride, END//stride):
        left = max(0, min(i-(stencil-2)//2, len(delta)-stencil))
        x = np.arange(left, left+stencil)-i
        pol = [Polynomial.fit(x, axis, stencil-1).convert()
               for axis in delta[left:left+stencil].T]
        sq = sum(p*p for p in pol)
        roots = sq.deriv().roots()
        for u in [0., 1.] + [z.real for z in roots if abs(z.imag)<1e-8 and 0<z.real<1]:
            t = (i+u-START/stride)*stride*DT
            r = float(np.linalg.norm([p(u) for p in pol]))
            if best is None or r < best["range_m"]:
                best = dict(range_m=r, seconds=float(t))
    return best


def inertial_positions(data):
    return np.array([[inertial(np.r_[r, np.zeros(3)], (i-START)*DT)[:3]
                      for r in xyz] for i, xyz in enumerate(data)])


def initial_states(data, initialization):
    n, stride = initialization
    history = inertial_positions(data[:START+1])[START-(n-1)*stride:START+1:stride]
    return initialize(history, stride*DT)


def compare(data, initialization=(9,1), max_step=120):
    transformed = inertial_positions(data[:END+1])
    n, stride = initialization
    states = initial_states(data, initialization)
    seconds = np.arange(END-START+1)*DT
    # GPS MEO: drag off; fixed pole/spin, central gravity + J2 only.
    tracks = [orbit(y, seconds[-1], density=0., step=max_step) for y in states]
    predicted = np.array([tr(seconds).T for tr in tracks]).transpose(1,0,2)
    truth = transformed[START:END+1]
    err = truth - predicted[:,:,:3]
    rtn = np.array([[frame(state) @ e for state,e in zip(states_at_t, errors_at_t)]
                    for states_at_t,errors_at_t in zip(predicted, err)])
    ranges = []
    for pair in PAIRS:
        a,b = pair
        pred_range = np.linalg.norm(predicted[:,a,:3]-predicted[:,b,:3], axis=1)
        ref_range = np.linalg.norm(truth[:,a]-truth[:,b], axis=1)
        lower, upper, t = closest(tracks[a],tracks[b],end=float(seconds[-1]),tol=.01)
        ranges.append(dict(pair=[IDS[a],IDS[b]], bracket_m=[lower,upper],
                           seconds=t, minimum_at_initial_epoch=(t==0.),
                           sample_max_abs_range_error_m=float(np.max(abs(pred_range-ref_range))),
                           sample_min_m=float(ref_range.min()),
                           sample_min_seconds=int(seconds[ref_range.argmin()])))
    return dict(history=n,stride=stride,max_step_s=max_step,
                max_position_error_m=np.linalg.norm(err[1:],axis=-1).max(axis=0).tolist(),
                rms_position_error_m=np.sqrt((err[1:]**2).sum(axis=-1).mean(axis=0)).tolist(),
                horizons={str(i*DT//60):{"position_m":np.linalg.norm(err[i],axis=-1).tolist(),
                                       "rtn_m":rtn[i].tolist()} for i in (6,12,24,36)},
                pairs=ranges)


def experiment():
    products = {name:read_fixture((HERE/("gnss_"+name.lower()+".txt")).read_text(),count)
                for name, (_,count,_,_) in SOURCES.items()}
    out = dict(satellites=IDS, start_gpst="2021-04-28T19:00:00",
               end_gpst="2021-04-28T22:00:00", products={})
    for name, data in products.items():
        # Both products use the exact same reference interpolation support.
        data = data[:55]
        refs = [{"pair":[IDS[i] for i in pair],
                 "five_min_9":reference(data,pair),
                 "five_min_7":reference(data,pair,stencil=7),
                 "fifteen_min_7":reference(data,pair,stride=3,stencil=7)}
                for pair in PAIRS]
        runs = [compare(data, cfg, step) for cfg,step in
                (((9,1),120),((9,1),30),((13,1),120),((5,3),120),((5,1),120))]
        for run in runs:
            for row,ref in zip(run["pairs"],refs):
                row["range_delta_m"] = row["bracket_m"][1]-ref["five_min_9"]["range_m"]
                row["time_delta_s"] = row["seconds"]-ref["five_min_9"]["seconds"]
        out["products"][name] = dict(references=refs,runs=runs)
    code, grgs = (products[k][START:END+1] for k in ("CODE","GRGS"))
    out["product_comparison"] = dict(
        max_position_difference_m=np.linalg.norm(code-grgs,axis=-1).max(axis=0).tolist(),
        pair_max_abs_range_difference_m=[
            float(np.max(abs(np.linalg.norm(code[:,a]-code[:,b],axis=-1)-
                             np.linalg.norm(grgs[:,a]-grgs[:,b],axis=-1)))) for a,b in PAIRS],
        reference_minimum_difference=[
            {"range_m":a["five_min_9"]["range_m"]-b["five_min_9"]["range_m"],
             "seconds":a["five_min_9"]["seconds"]-b["five_min_9"]["seconds"]}
            for a,b in zip(out["products"]["CODE"]["references"],out["products"]["GRGS"]["references"])])
    return out


if __name__ == "__main__":
    if len(sys.argv)==2:
        freeze(Path(sys.argv[1]))
    else:
        print(json.dumps(experiment(),indent=2,allow_nan=False))
