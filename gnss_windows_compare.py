"""Compare the blind multi-start replay between two pinned GNSS products."""
import json
from pathlib import Path
import numpy as np

from gnss_dense import HERE, read_fixture
from gnss_windows import replay


def compare(code, grgs):
    a, b = replay(code), replay(grgs)
    if a["starts"] != b["starts"] or a["horizon_s"] != b["horizon_s"]:
        raise ValueError("protocol mismatch")
    rows = []
    for ar, br in zip(a["rows"], b["rows"]):
        pairs = []
        for ap, bp in zip(ar["pairs"], br["pairs"]):
            pairs.append(dict(pair=ap["pair"],
                              max_position_error_delta_m=bp["max_position_error_m"] - ap["max_position_error_m"],
                              range_error_delta_m=bp["max_sample_range_error_m"] - ap["max_sample_range_error_m"],
                              code_min_offset_s=ap["sample_min_offset_s"],
                              grgs_min_offset_s=bp["sample_min_offset_s"],
                              code_min_m=ap["sample_min_m"], grgs_min_m=bp["sample_min_m"]))
        rows.append(dict(start_epoch=ar["start_epoch"], pairs=pairs))
    return dict(products=["CODE", "GRGS"], starts=a["starts"], horizon_s=a["horizon_s"], rows=rows)


if __name__ == "__main__":
    code = read_fixture((HERE / "gnss_code.txt").read_text(), 73)
    grgs = read_fixture((HERE / "gnss_grgs.txt").read_text(), 55)
    print(json.dumps(compare(code, grgs), indent=2, allow_nan=False))
