#!/bin/bash
# measure.sh: run measure.py with the box python (numpy, OpenCV).
set -e
mkdir -p out
/opt/tools/venv/bin/python measure.py
