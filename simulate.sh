#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp planner.py dispersion.py "$tmp/"
(
    cd "$tmp"
    python planner.py > simulation.json
    python dispersion.py > ensemble.json
    python -c 'from dispersion import run; import json; print(json.dumps(run(512,2,3051),indent=2,allow_nan=False))' > holdout.json
)
cp "$tmp"/*.json .
python -m unittest -v
