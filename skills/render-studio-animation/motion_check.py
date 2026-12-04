"""Read an animation pass as numbers: pops, mechanical spacing, foot slide, anticipation, dead holds and blinks.

Run it with ``sandbox.run {runtime: "python", entry: "motion_check.py", argv: ["motion_spec.json"]}``, with the spec
the tracks file and this script as inputs. Standard library and numpy only, so it runs on every engine. Tracks are
per-frame positions of named controls: world metres dumped from Blender or pixels from a 2D rig page. It writes
``out/report.json``, a ``studio.report.v1`` envelope: checks A01 to A06 with the worst hits in ``value`` and their
spans in ``where`` (shot seconds, frame f maps to (f - first frame) / fps), plus the extra key ``speed_curves`` for
the spacing chart. Thresholds are starting values; calibrate them on approved shots and pass them in ``thresholds``.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

THRESHOLDS = {
    "pop_ratio": 2.0,          # a frame step over 2x the mean of its two neighbours ...
    "pop_floor": 1.5,          # ... and over 1.5x the track's median moving step
    "linear_frames": 12,       # constant speed for this many frames reads as mechanical
    "linear_cv": 0.05,
    "slide_max_m": 0.02,       # horizontal travel of a planted foot over one contact
    "move_m": 0.008,           # a speed peak over 8 mm a frame (about 0.2 m/s at 24 fps) is a big move
    "move_px": 3.0,            # the same for pixel tracks
    "antic_min": 3,            # anticipation lasts 3 to 8 frames
    "antic_max": 8,
    "antic_depth": 0.03,       # and moves back at least 3% of the move's length
    "freeze_frames": 24,       # no control moves for this long outside a hold (use 5 for 2D cut-out)
    "still_m": 0.0005,         # a step smaller than this is no motion (pixels: still_px)
    "still_px": 0.5,
    "blink_frames": [4, 6],
}


def in_spans(frame: int, spans: list) -> bool:
    return any(a <= frame <= b for a, b in spans)


def runs(mask: np.ndarray) -> list[tuple[int, int]]:
    """Inclusive (first, last) index pairs of the True runs in a boolean array."""
    edges = np.diff(np.concatenate(([0], mask.astype(np.int8), [0])))
    return list(zip(np.flatnonzero(edges == 1).tolist(), (np.flatnonzero(edges == -1) - 1).tolist()))


def canonical_digest(doc) -> str:
    """sha256 of the canonical JSON (sorted keys, no spaces, UTF-8), as the studio kit's ``digest``."""
    return hashlib.sha256(json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
                          .encode("utf-8")).hexdigest()


def envelope(kind: str, inputs: dict, thresholds: dict, checks: list, **extra) -> dict:
    """A ``studio.report.v1`` report; ``blockers_failed`` and ``verdict`` come from the checks only."""
    me = Path(__file__)
    failed = [c["id"] for c in checks if c["kind"] == "blocker" and c["status"] == "fail"]
    raised = [{"id": c["id"]} for c in checks if c["kind"] == "warning" and c["status"] == "fail"]
    return {"schema": "studio.report.v1", "kind": kind, "inputs": inputs,
            "code_digest": canonical_digest(sorted([[me.name, hashlib.sha256(me.read_bytes()).hexdigest()]])),
            "thresholds": thresholds, "thresholds_sha256": canonical_digest(thresholds), "checks": checks,
            "blockers_failed": failed, "warnings_raised": raised, "verdict": "fail" if failed else "pass", **extra}


def span_of(hit: dict) -> tuple[int, int]:
    """The inclusive frame span a hit is about."""
    if "frames" in hit:
        return int(hit["frames"][0]), int(hit["frames"][1])
    f = int(hit.get("frame", hit.get("peak_frame", 0)))
    return f, f


def result(cid: str, kind: str, hits: list, limit, f0: int, fps: float, applicable: bool = True,
           reason: str | None = None) -> dict:
    status = "not_applicable" if not applicable else ("fail" if hits else "pass")
    where = []
    for hit in hits[:20]:
        a, b = span_of(hit)
        where.append({"t0": round((a - f0) / fps, 4), "t1": round((b - f0 + 1) / fps, 4),
                      **({"cue": hit["track"]} if "track" in hit else {})})
    return {"id": cid, "kind": kind, "status": status, "value": hits[:20], "count": len(hits), "limit": limit,
            "where": where, "tool": "motion_check.py", **({"reason": reason} if reason else {})}


def analyse(spec: dict, tracks: dict, t: dict) -> dict:
    frames = list(tracks["frames"])
    f0 = frames[0]
    holds = spec.get("holds", [])
    pixels = spec.get("units", "m") == "px"
    scale = float(spec.get("px_per_m", 1.0)) if pixels else 1.0
    still = t["still_px"] if pixels else t["still_m"]
    big = t["move_px"] if pixels else t["move_m"]
    machine = set(spec.get("mechanical_ok", []))
    pops, linear, slides, antic, curves = [], [], [], [], {}
    steps_all = []
    for name, pts in tracks["points"].items():
        p = np.asarray(pts, dtype=float)
        step = np.linalg.norm(np.diff(p, axis=0), axis=1)
        steps_all.append(step)
        curves[name] = [round(float(s), 5) for s in step]
        moving = step[step > still]
        if not len(moving):
            continue
        med = float(np.median(moving))
        for i in range(1, len(step) - 1):
            frame = f0 + i + 1
            if in_spans(frame, holds):
                continue
            if step[i] > t["pop_ratio"] * (step[i - 1] + step[i + 1]) / 2 and step[i] > t["pop_floor"] * med:
                pops.append({"track": name, "frame": frame, "step": round(float(step[i]), 5)})
        if name not in machine:
            for a, b in runs(step > still):
                for s in range(a, b - t["linear_frames"] + 2):
                    seg = step[s:s + t["linear_frames"]]
                    if float(seg.std() / seg.mean()) < t["linear_cv"]:
                        linear.append({"track": name, "frames": [f0 + s + 1, f0 + s + t["linear_frames"]]})
                        break
        last_peak = -99
        for peak in range(2, len(step) - 2):
            near = step[max(0, peak - 6):peak + 7]
            if not (step[peak] > big and step[peak] == near.max() and step[peak] >= 1.5 * near.min()
                    and peak - last_peak >= 12):
                continue
            last_peak = peak
            lo, hi = max(0, peak - 14), min(len(p) - 1, peak + 6)
            axis = p[hi] - p[lo]
            length = float(np.linalg.norm(axis))
            if length <= still:
                continue
            proj = (p[lo:peak + 1] - p[lo]) @ (axis / length)
            back = int(np.argmin(proj))
            depth = -float(proj[back])
            start = int(np.flatnonzero(proj[:back + 1] > -0.1 * depth)[-1]) if depth > 0 else back
            lead = back - start
            ok = depth >= t["antic_depth"] * length and t["antic_min"] <= lead <= t["antic_max"]
            entry = {"track": name, "peak_frame": f0 + peak + 1, "counter_frames": lead,
                     "counter_depth": round(depth / length, 3)}
            if not ok:
                antic.append(entry)
    contacts = spec.get("contacts", {})
    for name, spans in contacts.items():
        p = np.asarray(tracks["points"][name], dtype=float)
        flat = p[:, :2] if p.shape[1] == 3 else p[:, :1]
        for a, b in spans:
            seg = flat[a - f0:b - f0 + 1]
            travel = float(np.linalg.norm(np.diff(seg, axis=0), axis=1).sum()) / scale
            if travel > t["slide_max_m"]:
                slides.append({"track": name, "frames": [a, b], "travel_m": round(travel, 4)})
    still_all = np.all(np.vstack(steps_all) <= still, axis=0) if steps_all else np.zeros(0, bool)
    freezes = [{"frames": [f0 + a + 1, f0 + b + 1]} for a, b in runs(still_all)
               if b - a + 1 >= t["freeze_frames"] and not in_spans(f0 + a + 1, holds)]
    blinks = []
    cues = [c for c in spec.get("mouth_cues", []) if c.get("value") != "X"]
    fps = float(spec["fps"])
    lo_b, hi_b = t["blink_frames"]
    for a, b in spec.get("blinks", []):
        mid_speech = [c for c in cues if c["start"] * fps <= b and c["end"] * fps >= a]
        if not lo_b <= b - a + 1 <= hi_b or mid_speech:
            blinks.append({"frames": [a, b], "length": b - a + 1, "during_cue": bool(mid_speech)})
    checks = [result("A01", "blocker", pops, f"step > {t['pop_ratio']}x neighbours", f0, fps),
              result("A02", "warning", linear, f"speed CV < {t['linear_cv']} for {t['linear_frames']} frames", f0, fps),
              result("A03", "blocker", slides, f"{t['slide_max_m']} m per contact", f0, fps, bool(contacts),
                     None if contacts else "no contacts declared"),
              result("A04", "warning", antic, f"{t['antic_min']}-{t['antic_max']} frames back", f0, fps),
              result("A05", "warning", freezes, f"{t['freeze_frames']} still frames outside holds", f0, fps),
              result("A06", "warning", blinks, f"{lo_b}-{hi_b} frames, never inside a spoken cue", f0, fps,
                     bool(spec.get("blinks")), None if spec.get("blinks") else "no blinks listed")]
    return {"checks": checks, "extra": {"shot": spec.get("shot"), "pass": spec.get("pass"), "fps": fps,
                                        "first_frame": f0, "units": "px" if pixels else "m", "speed_curves": curves}}


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] in ("-h", "--help"):
        print("usage: motion_check.py motion_spec.json   (writes out/report.json, a studio.report.v1 envelope)")
        return 0 if argv and argv[0] in ("-h", "--help") else 2
    spec_path = Path(argv[0])
    spec = json.loads(spec_path.read_text())
    tracks_path = spec_path.parent / spec["tracks"]
    tracks = json.loads(tracks_path.read_text())
    t = {**THRESHOLDS, **spec.get("thresholds", {})}
    found = analyse(spec, tracks, t)
    inputs = {spec_path.name: hashlib.sha256(spec_path.read_bytes()).hexdigest(),
              spec["tracks"]: hashlib.sha256(tracks_path.read_bytes()).hexdigest()}
    report = envelope("anim.motion", inputs, t, found["checks"], **found["extra"])
    Path("out").mkdir(exist_ok=True)
    Path("out/report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps({c["id"]: [c["status"], c["count"]] for c in report["checks"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
