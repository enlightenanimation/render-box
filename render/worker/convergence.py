"""``measure.convergence``: the observed order of accuracy of a solver, and the drift of what it should conserve.

``params.errors`` is a ``.json`` the solver's own check writes: ``{"scheme_order": p, "levels": [{"h", "error"}, ...],
"conserved": {"name", "values": [...]}?}``. ``levels`` are at least three resolutions of the same case (``h`` the step
or cell size, ``error`` a norm of the difference from the closed-form answer, or from the finest level). The observed
order is the least-squares slope of log(error) against log(h); each neighbouring pair's order is reported beside it.

Checks (``out/metrics.json``, ``studio.report.v1``): ``levels`` (three or more distinct positive ``h`` with positive
finite errors), ``decreasing`` (the error falls as ``h`` falls) and ``order`` (the observed order within ``tolerance``,
default 0.3, of ``scheme_order``) are blockers; ``asymptotic`` (the finest pair's order within the same tolerance of
the scheme's: the levels are in the convergent range) is a warning; ``drift``, when ``conserved`` is given, is a
blocker: the largest departure of the logged quantity from its first value, relative to that value's size, at most
``drift_tolerance`` (default 0.001). It reads numbers only, so it needs no solver in the image.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
from pathlib import Path
from typing import Any, Mapping

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402
import physics_fit as F  # noqa: E402

rr = F.rr
OP = "measure.convergence"
TOOL = "render-box convergence v1"
LEVELS_MAX = 64
VALUES_MAX = 1_000_000


def code_digest() -> str:
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def _number(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def observed_order(levels: list[tuple[float, float]]) -> tuple[float, list[float]]:
    """The least-squares slope of log(error) on log(h), and each neighbouring pair's slope (coarse to fine)."""
    xs, ys = [math.log(h) for h, _ in levels], [math.log(e) for _, e in levels]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    pairs = [(ys[k] - ys[k + 1]) / (xs[k] - xs[k + 1]) for k in range(len(xs) - 1)]
    return slope, pairs


def report(doc: Any, tolerance: float, drift_tolerance: float, inputs: Mapping[str, str]) -> dict[str, Any]:
    if not isinstance(doc, dict) or not _number(doc.get("scheme_order")) or not 0 < doc["scheme_order"] <= 12:
        P.fail("params.errors holds scheme_order, the order the scheme should show (above 0, at most 12)")
    rows = doc.get("levels")
    if not isinstance(rows, list) or not 1 <= len(rows) <= LEVELS_MAX or not all(
            isinstance(r, dict) and _number(r.get("h")) and _number(r.get("error")) for r in rows):
        P.fail(f"params.errors levels lists 1 to {LEVELS_MAX} {{h, error}} rows of numbers")
    scheme = float(doc["scheme_order"])
    levels = sorted({(float(r["h"]), float(r["error"])) for r in rows}, reverse=True)
    usable = len({h for h, _ in levels}) == len(levels) >= 3 and all(h > 0 and e > 0 for h, e in levels)
    checks = [rr.check("levels", "blocker", "pass" if usable else "fail", len(levels), 3, tool=TOOL,
                       reason=None if usable else "three or more distinct positive h, each with one positive error")]
    quality: dict[str, float] = {}
    extra: dict[str, Any] = {"scheme_order": scheme, "levels": [{"h": h, "error": e} for h, e in levels]}
    if usable:
        order, pairs = observed_order(levels)
        falling = all(a[1] > b[1] for a, b in zip(levels, levels[1:]))
        off, off_fine = abs(order - scheme), abs(pairs[-1] - scheme)
        checks += [rr.check("decreasing", "blocker", "pass" if falling else "fail", falling, True, tool=TOOL),
                   rr.check("order", "blocker", "pass" if off <= tolerance else "fail", round(order, 4), scheme, tool=TOOL),
                   rr.check("asymptotic", "warning", "pass" if off_fine <= tolerance else "fail", round(pairs[-1], 4),
                            scheme, tool=TOOL)]
        quality = {"order": max(0.0, 1.0 - off / tolerance), "asymptotic": max(0.0, 1.0 - off_fine / tolerance)}
        extra.update(observed_order=round(order, 6), pair_orders=[round(p, 6) for p in pairs])
    else:
        checks.append(rr.not_measured("order", "blocker", scheme, tool=TOOL, reason="too few usable levels"))
    kept = doc.get("conserved")
    if kept is not None:
        values = kept.get("values") if isinstance(kept, dict) else None
        if not isinstance(values, list) or not 2 <= len(values) <= VALUES_MAX or not all(
                isinstance(v, (int, float)) and not isinstance(v, bool) for v in values):
            P.fail(f"params.errors conserved is {{name, values}} with 2 to {VALUES_MAX:,} numbers")
        if all(math.isfinite(v) for v in values):
            size = max(abs(values[0]), 1e-12)
            drift = max(abs(v - values[0]) for v in values) / size
            checks.append(rr.check("drift", "blocker", "pass" if drift <= drift_tolerance else "fail", float(f"{drift:.6g}"),
                                   drift_tolerance, tool=TOOL))
            quality["drift"] = max(0.0, 1.0 - drift / drift_tolerance)
            extra["conserved"] = {"name": str(kept.get("name", "conserved"))[:80], "first": values[0], "drift": drift,
                                  "samples": len(values)}
        else:
            checks.append(rr.not_measured("drift", "blocker", drift_tolerance, tool=TOOL,
                                          reason="the conserved quantity is not finite at every sample"))
    out = rr.metrics_doc(OP, inputs=inputs, thresholds={"tolerance": tolerance, "drift_tolerance": drift_tolerance},
                         checks=checks, code_digest=code_digest(), quality=quality, extra=extra)
    problems = rr.metrics_problems(out)
    if problems:
        raise P.PhysicsFailure(f"the report breaks its rules: {problems[0]}")
    return out


def verb_measure(spec: Mapping[str, Any]) -> dict[str, Any]:
    params = spec["params"]
    tolerance, drift_tolerance = float(params.get("tolerance", 0.3)), float(params.get("drift_tolerance", 0.001))
    if not 0 < tolerance <= 2 or not 0 < drift_tolerance <= 1:
        P.fail("params.tolerance is above 0 and at most 2; params.drift_tolerance above 0 and at most 1")
    path = Path(params["errors"])
    try:
        doc = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        P.fail(f"params.errors is not JSON: {str(e)[:200]}")
    out = report(doc, tolerance, drift_tolerance, {path.name: P._sha(path)})
    P.OUT.mkdir(exist_ok=True)
    (P.OUT / "metrics.json").write_text(json.dumps(out, sort_keys=True, indent=1) + "\n")
    return out


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "measure":
        print("usage: convergence.py measure <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: verb_measure(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
