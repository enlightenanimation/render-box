#!/usr/bin/env bash
# sandbox.run {runtime: "bash", entry: "run_depth.sh", argv: ["frames/"]} with depth_bands.py and at most 63 frames.
# Needs the light set's ml venv and Depth Anything V2 Small weights (the open and the hosted image carry them).
# A missing model writes status "not_measured" and exits 1.
set -euo pipefail
exec /opt/tools/ml/bin/python depth_bands.py "$@"
