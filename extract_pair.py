"""Extract a fixed GPS-time IGS14 position fixture from GeoRinex's SP3 test file."""
from datetime import datetime, timedelta
from hashlib import sha1
from pathlib import Path
import sys


def extract(raw):
    blob = b"blob %d\0" % len(raw) + raw
    if sha1(blob).hexdigest() != "ce41f1196690276ad6ffbcf734e9570da57a9daa":
        raise ValueError("unexpected source blob")
    epochs = []
    for line in raw.decode("ascii").splitlines():
        if line.startswith("* "):
            *parts, sec = line.split()[1:]
            stamp = datetime(*map(int, parts))
            if float(sec) != 0 or stamp != datetime(2017, 2, 14) + timedelta(minutes=15*len(epochs)):
                raise ValueError("unexpected GPS timestamp")
            epochs.append([stamp.isoformat()])
        elif line.startswith(("PG20 ", "PG29 ")):
            name, x, y, z, *_ = line.split()
            if (len(epochs[-1]), name) not in ((1, "PG20"), (4, "PG29")):
                raise ValueError("missing or reordered satellite")
            epochs[-1].extend([x, y, z])
    if len(epochs) != 96 or any(len(row) != 7 for row in epochs):
        raise ValueError("incomplete pair")
    return "".join(" ".join(row) + "\n" for row in epochs[7:27])


if __name__ == "__main__":
    print(extract(Path(sys.argv[1]).read_bytes()), end="")
