"""Check the full set of required weights and the median warm timing for one proposed model.

Input is one JSON object containing weights (artifact name to byte count),
warm_seconds (at least two successful warm calls on the same device and workload), and
rights_checked (true only after code and weight rights have been reviewed).
This tool does not download, execute or publish a model.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from statistics import median

MAX_BYTES = 2_000_000_000
MAX_WARM_S = 300
MIN_WARM_RUNS = 2


def evaluate(spec):
    if not isinstance(spec, dict):
        raise ValueError("Expected one candidate object")
    weights, warm = spec.get("weights"), spec.get("warm_seconds")
    if weights is not None and (not isinstance(weights, dict) or any(
            not k.strip() or type(n) is not int or n <= 0 for k, n in weights.items())):
        raise ValueError("Supply the positive byte count of each required checkpoint")
    if warm is not None and (not isinstance(warm, list) or any(
            type(s) not in (int, float) or not math.isfinite(s) or s <= 0 for s in warm)):
        raise ValueError("Warm times must be positive finite seconds")
    size = sum(weights.values()) if weights is not None else None
    runs = len(warm or [])
    seconds = median(warm) if runs >= MIN_WARM_RUNS else None
    missing = []
    over = []
    if size is None:
        missing.append("weights")
    elif size > MAX_BYTES:
        over.append("weights")
    if seconds is None:
        missing.append("warm_seconds")
    elif seconds > MAX_WARM_S:
        over.append("warm_seconds")
    if spec.get("rights_checked") is not True:
        missing.append("rights_review")
    return {"weight_bytes": size, "median_warm_s": seconds, "warm_runs": runs,
            "missing": missing, "over_budget": over,
            "decision": "over_budget" if over else "needs_evidence" if missing else "within_budget"}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("spec", type=Path)
    args = ap.parse_args()
    try:
        result = evaluate(json.loads(args.spec.read_text(encoding="utf-8")))
    except (OSError, ValueError, OverflowError) as exc:
        ap.error(str(exc))
    print(json.dumps(result, indent=2))
    return int(result["decision"] != "within_budget")


if __name__ == "__main__":
    raise SystemExit(main())
