"""Edit-round checks E01-E07 (blockers) and E08 (a warning) for one cut, written as a studio.report.v1 envelope in out/report.json.

Standard library only, so it runs as `sandbox.run {runtime: python, entry: edit_check.py, argv: [edit_spec.json]}`
on any host. It reads the round's OTIO JSON itself (no opentimelineio import), the detected cuts from PySceneDetect's
list-scenes CSV or a JSON list, the dialogue words from audio.transcribe's transcript.json, and the rhythm plan.
Every threshold is in THRESHOLDS and is copied with its sha256 into the report: they are starting values.
"""

from __future__ import annotations

import csv
import hashlib
import json
import statistics
import sys
from pathlib import Path

THRESHOLDS = {
    "conform_tolerance_frames": 2,      # E01: detected cut within this of the OTIO cut, both ways
    "word_margin_s": 0.02,              # E02: an audio edit this far inside a word counts as cutting it
    "runtime_tolerance": {"1": 0.10, "2": 0.08, "3": 0.02, "4": 0.02},   # E03, by round
    "min_cv": 0.25,                     # E04: shot-length standard deviation over mean
    "equal_run_max": 2,                 # E04: at most this many equal-length shots in a row (within 1 frame)
    "turn_hold_ratio": 2.0,             # E05: one shot at the turn this many times the median, or
    "turn_burst_frames": 24,            # E05: three shots in a row under this many frames
    "beat_snap_frames": 1,              # E06: a cut this close to a beat must be a declared hero cut
    "max_hero_cuts": 2,                 # E06
    "shot_range_slack": 0.25,           # E07 warning: shot outside its planned range by more than this share
}


def frames(rt: dict, fps: float) -> int:
    """A RationalTime dict in frames at the film's fps."""
    return round(float(rt["value"]) * fps / float(rt["rate"]))


def otio_tracks(otio: dict, fps: float) -> list[dict]:
    """Each track as {kind, name, items: [{kind, name, shot, start, end, meta}]} in timeline frames."""
    out = []
    for track in otio["tracks"]["children"]:
        pos, items = 0, []
        for child in track.get("children", []):
            schema = child.get("OTIO_SCHEMA", "")
            if schema.startswith("Transition"):
                items.append({"kind": "transition", "start": pos, "end": pos, "name": child.get("name", "")})
                continue
            length = frames(child["source_range"]["duration"], fps)
            meta = child.get("metadata", {}).get("studio", {})
            items.append({"kind": "gap" if schema.startswith("Gap") else "clip", "name": child.get("name", ""),
                          "shot": meta.get("shot", child.get("name", "")), "start": pos, "end": pos + length,
                          "meta": meta})
            pos += length
        out.append({"kind": track.get("kind", "Video"), "name": track.get("name", ""), "items": items})
    return out


def detected_cuts(path: Path, fps: float) -> list[int]:
    """Cut frames from a JSON list of frames, or from PySceneDetect's scene CSV (start time of scenes 2..n)."""
    if path.suffix == ".json":
        return sorted(int(f) for f in json.loads(path.read_text()))
    rows = path.read_text().splitlines()
    if rows and rows[0].startswith("Timecode List"):
        rows = rows[1:]
    starts = [float(r["Start Time (seconds)"]) for r in csv.DictReader(rows)]
    return sorted(round(s * fps) for s in starts[1:])


def words(node) -> list[dict]:
    """Every {word|text, start, end} dict anywhere in a transcript JSON, as {w, t0, t1} in seconds."""
    found = []
    if isinstance(node, dict):
        if "start" in node and "end" in node and ("word" in node or "text" in node):
            found.append({"w": str(node.get("word", node.get("text", ""))).strip(), "t0": float(node["start"]),
                          "t1": float(node["end"])})
        else:
            for value in node.values():
                found += words(value)
    elif isinstance(node, list):
        for value in node:
            found += words(value)
    return [w for w in found if w["w"] and w["t1"] > w["t0"]]


def check(cid: str, ok: bool | None, value, limit, where=None, kind="blocker", reason=None) -> dict:
    status = "not_applicable" if ok is None else ("pass" if ok else "fail")
    row = {"id": cid, "kind": kind, "status": status, "value": value, "limit": limit, "where": where or [],
           "tool": "edit_check.py"}
    if reason:
        row["reason"] = reason
    return row


def run(spec: dict, base: Path) -> dict:
    fps = float(spec["fps"])
    rnd = str(spec["round"])
    tracks = otio_tracks(json.loads((base / spec["otio"]).read_text()), fps)
    video = next(t for t in tracks if t["kind"] == "Video")
    shots = [i for i in video["items"] if i["kind"] == "clip"]
    soft = {i["start"] for i in video["items"] if i["kind"] == "transition"}
    cuts = [s["start"] for s in shots[1:]]
    plan = json.loads((base / spec["rhythm_plan"]).read_text())
    lengths = [s["end"] - s["start"] for s in shots]
    checks = []

    # E01 conform: every hard OTIO cut is in the render and the render has no extra cut.
    tol = THRESHOLDS["conform_tolerance_frames"]
    if spec.get("detected"):
        found = detected_cuts(base / spec["detected"], fps)
        hard = [c for c in cuts if c not in soft]
        missing = [c for c in hard if not any(abs(c - d) <= tol for d in found)]
        extra = [d for d in found if not any(abs(c - d) <= tol for c in cuts)]
        checks.append(check("E01", not missing and not extra, {"missing": missing, "extra": extra}, tol,
                            [{"t0": f / fps, "t1": f / fps} for f in missing + extra]))
    else:
        checks.append(check("E01", False, "not_measured", tol, reason="no detected cuts given"))

    # E02 no audio edit inside a dialogue word.
    margin = THRESHOLDS["word_margin_s"]
    dialogue = [t for t in tracks if t["kind"] == "Audio" and "dialogue" in t["name"].lower()]
    if dialogue and spec.get("transcript"):
        ws = words(json.loads((base / spec["transcript"]).read_text()))
        edges = sorted({e / fps for t in dialogue for i in t["items"] if i["kind"] == "clip"
                        for e in (i["start"], i["end"])})
        hits = [{"t0": w["t0"], "t1": w["t1"], "cue": w["w"]} for w in ws for e in edges
                if w["t0"] + margin < e < w["t1"] - margin]
        checks.append(check("E02", not hits, len(hits), 0, hits))
    else:
        checks.append(check("E02", None, None, 0, reason="no dialogue track or no transcript"))

    # E03 runtime against the brief, tolerance by round.
    target = float(spec["target_runtime_s"])
    runtime = sum(lengths) / fps
    share = THRESHOLDS["runtime_tolerance"][rnd]
    checks.append(check("E03", abs(runtime - target) <= share * target, round(runtime, 3),
                        [round(target * (1 - share), 3), round(target * (1 + share), 3)]))

    # E04 rhythm is not mechanical: spread, and no long run of equal lengths.
    mean = statistics.mean(lengths)
    cv = statistics.pstdev(lengths) / mean if len(lengths) > 1 else 0.0
    run_len, worst = 1, 1
    for a, b in zip(lengths, lengths[1:]):
        run_len = run_len + 1 if abs(a - b) <= 1 else 1
        worst = max(worst, run_len)
    ok = cv >= THRESHOLDS["min_cv"] and worst <= THRESHOLDS["equal_run_max"]
    checks.append(check("E04", ok, {"cv": round(cv, 3), "equal_run": worst},
                        {"min_cv": THRESHOLDS["min_cv"], "equal_run_max": THRESHOLDS["equal_run_max"]}))

    # E05 the turn breaks the pattern: one long hold, or a burst of three short shots.
    turn = plan.get("turn_shot")
    if turn and rnd != "1":
        idx = next((n for n, s in enumerate(shots) if s["shot"] == turn), None)
        med = statistics.median(lengths)
        near = lengths[max(0, (idx or 0) - 2):(idx or 0) + 3] if idx is not None else []
        hold = idx is not None and lengths[idx] >= THRESHOLDS["turn_hold_ratio"] * med
        burst = any(all(x < THRESHOLDS["turn_burst_frames"] for x in near[k:k + 3]) for k in range(len(near) - 2))
        checks.append(check("E05", hold or burst, {"turn_frames": lengths[idx] if idx is not None else None,
                                                   "median_frames": med}, THRESHOLDS["turn_hold_ratio"]))
    else:
        checks.append(check("E05", None, None, None, reason="round 1 or no turn_shot in the plan"))

    # E06 cuts near a beat must be declared hero cuts, and there are at most two of them.
    if spec.get("beats_s"):
        beats = [round(float(b) * fps) for b in spec["beats_s"]]
        heroes = {s["start"] for s in shots if s["meta"].get("hero_cut")}
        snapped = [c for c in cuts if any(abs(c - b) <= THRESHOLDS["beat_snap_frames"] for b in beats)]
        undeclared = [c for c in snapped if c not in heroes]
        ok = not undeclared and len(heroes) <= THRESHOLDS["max_hero_cuts"]
        checks.append(check("E06", ok, {"undeclared": undeclared, "heroes": len(heroes)},
                            THRESHOLDS["max_hero_cuts"], [{"t0": c / fps, "t1": c / fps} for c in undeclared]))
    else:
        checks.append(check("E06", None, None, None, reason="no beats yet (temp score not placed)"))

    # E07 every planned shot is in the cut, in plan order; lengths far outside the planned range only warn.
    order = [s["shot"] for s in shots]
    planned = [p["shot"] for p in plan["shots"] if not p.get("dropped")]
    in_order = [s for s in order if s in planned] == planned
    checks.append(check("E07", in_order and set(planned) <= set(order),
                        {"missing": [p for p in planned if p not in order]}, "all planned shots, in order"))
    slack = THRESHOLDS["shot_range_slack"]
    ranges = {p["shot"]: p["frames"] for p in plan["shots"] if "frames" in p}
    far = [{"t0": s["start"] / fps, "t1": s["end"] / fps, "cue": s["shot"]} for s in shots if s["shot"] in ranges
           and not ranges[s["shot"]][0] * (1 - slack) <= s["end"] - s["start"] <= ranges[s["shot"]][1] * (1 + slack)]
    if rnd != "1":
        checks.append(check("E08", not far, len(far), slack, far, kind="warning"))

    failed = [c["id"] for c in checks if c["kind"] == "blocker" and c["status"] == "fail"]
    thresholds = json.dumps(THRESHOLDS, sort_keys=True, separators=(",", ":"))
    inputs = {k: hashlib.sha256((base / spec[k]).read_bytes()).hexdigest()
              for k in ("otio", "rhythm_plan", "detected", "transcript") if spec.get(k)}
    return {"schema": "studio.report.v1", "kind": "edit", "inputs": inputs,
            "code_digest": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "thresholds": THRESHOLDS,
            "thresholds_sha256": hashlib.sha256(thresholds.encode()).hexdigest(), "checks": checks,
            "blockers_failed": failed,
            "warnings_raised": [{"id": c["id"]} for c in checks if c["kind"] == "warning" and c["status"] == "fail"],
            "verdict": "fail" if failed else "pass",
            "shots": [{"shot": s["shot"], "start": s["start"], "frames": s["end"] - s["start"]} for s in shots]}


def main(argv: list[str]) -> int:
    spec_path = Path(argv[0])
    report = run(json.loads(spec_path.read_text()), spec_path.parent)
    Path("out").mkdir(exist_ok=True)
    Path("out/report.json").write_text(json.dumps(report, indent=1))
    print(report["verdict"], report["blockers_failed"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
