#!/bin/sh
set -eu
cd "$(dirname "$0")"
python saturn.py > results.txt
python geometry.py 2 > geometry48.txt
python geometry.py 3 > geometry72.txt
python stress.py > stress.txt
python audit.py > audit.txt
python monitor.py > monitor.txt
python phase.py > phase.txt
python latch.py > latch.txt
python -m unittest -v test_saturn.py test_latch.py
cat results.txt stress.txt
