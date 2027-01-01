"""Audit SP3 coverage before using an archive as a daily validation product."""
from datetime import datetime
from pathlib import Path
import json

SELECTED = ("G01", "G02", "G03", "G05")


def audit(path, selected=SELECTED):
    lines = Path(path).read_text(encoding="ascii").splitlines()
    if not lines or lines[-1] != "EOF":
        raise ValueError("SP3 EOF marker missing")
    if lines[0][:3] not in ("#cP", "#dP"):
        raise ValueError("unsupported SP3 header")
    try:
        header_epochs = int(lines[0][32:39])
        interval_s = float(lines[1].split()[3])
    except (IndexError, ValueError) as exc:
        raise ValueError("malformed SP3 metadata") from exc
    if interval_s <= 0:
        raise ValueError("invalid SP3 interval")
    epochs, current, seen = [], None, set()
    for line in lines:
        if line.startswith("*"):
            if current is not None:
                missing = sorted(set(selected) - seen)
                if missing:
                    raise ValueError(f"missing satellites at epoch: {missing}")
            fields = line.split()[1:7]
            if len(fields) != 6:
                raise ValueError("malformed epoch")
            year, month, day, hour, minute = map(int, fields[:5])
            second = float(fields[5])
            if second != int(second):
                raise ValueError("fractional epoch seconds unsupported")
            current = datetime(year, month, day, hour, minute, int(second))
            epochs.append(current)
            seen = set()
        elif line.startswith("P") and line[1:4] in selected:
            if current is None or line[1:4] in seen:
                raise ValueError("duplicate or misplaced satellite record")
            seen.add(line[1:4])
    if current is not None and sorted(set(selected) - seen):
        raise ValueError("missing satellites at final epoch")
    if not epochs:
        raise ValueError("no SP3 epochs")
    gaps = [(b-a).total_seconds() for a,b in zip(epochs, epochs[1:])]
    expected_daily = int(round(86400 / interval_s)) + 1
    contiguous = all(abs(g - interval_s) < 1e-6 for g in gaps)
    return dict(path=Path(path).name, header_epochs=header_epochs,
                body_epochs=len(epochs), interval_s=interval_s,
                first_utc=epochs[0].isoformat(), last_utc=epochs[-1].isoformat(),
                contiguous=contiguous, expected_daily_epochs=expected_daily,
                header_body_match=header_epochs == len(epochs),
                complete_daily=(len(epochs) == expected_daily and contiguous),
                selected=list(selected))


if __name__ == "__main__":
    here = Path(__file__).parent
    paths = [here / "source/COD0MGXFIN_20211180000_01D_05M_ORB.SP3",
             here / "source/grg21553.sp3"]
    print(json.dumps([audit(path) for path in paths], indent=2))
