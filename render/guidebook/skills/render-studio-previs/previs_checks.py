"""Previs gate: every previs.* check id, decided from the numbers your Blender dump wrote.

    /opt/tools/venv/bin/python previs_checks.py shots.json out/dump.json cuts.json out

Runs after Blender, with numpy and Pillow only, and never imports bpy (a file that does is GPL and never lives in
this repository, so measuring code stays your own script in the world). It writes out/report.json (a
studio.report.v1 envelope), out/camera/<shot>.json and out/depth/<shot>_f<frame>.png, and exits 1 when a blocker
fails. Untested template: run it on the tutorial previs and on one planted fault per id before trusting the bands,
which are starting values to calibrate.

The dump (studio.previs_dump.v1) your dump_previs.py writes from the saved scene:
    {"schema", "objects": [{"name", "collection"}],
     "shots": [{"id", "markers": [{"frame", "camera"}],
                "frames": [{"frame", "lens_mm", "sensor_mm", "sensor_fit", "matrix_world": [16 floats, row-major],
                            "shift": [x, y], "focus_m", "camera_inside": bool,
                            "boxes": {object: [x0, y0, x1, y1]}, "ground": {object: lowest z in m}}],
                "overlaps": {"<frame>": [[a, b, triangle_pairs]]},
                "depth": {"<frame>": [[metres or null] * 160] * 90}}]}
Boxes are 0..1 with y down, unclipped (a box may run past the frame). Every frame of the clip range is listed, measured
with the shot's own CAM_<id>, not the marker-bound active camera, so handle frames are measured too.
"""
import hashlib
import json
import math
import os
import sys

import numpy as np
from PIL import Image

#: Starting values. Headroom is the gap above the head as a share of frame height; size is the subject's unclipped
#: box height over frame height. One band per card `size`; shots.json may override only what the card states.
THRESHOLDS = {
    "lens_tolerance": 0.01, "sensor_mm": 36.0, "frustum_share": 0.95, "ground_m": 0.02, "axis_on_m": 0.05,
    "prefixes": {"SET_": "01_SET", "PRP_": "02_PROPS", "ACT_": "03_ACTORS", "CAM_": "04_CAMERAS", "LGT_": "05_LIGHTS"},
    "headroom": {"EWS": [0.0, 0.6], "WS": [0.03, 0.30], "MWS": [0.04, 0.20], "MS": [0.05, 0.15],
                 "MCU": [0.05, 0.10], "CU": [0.0, 0.06], "ECU": None},
    "size": {"EWS": [0.0, 0.15], "WS": [0.15, 0.60], "MWS": [0.60, 1.10], "MS": [1.10, 1.80],
             "MCU": [1.80, 3.00], "CU": [3.00, 5.00], "ECU": [5.00, 1000.0]},
}


def sha_file(path):
    """sha256 of a file, for the envelope's inputs and code digest."""
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def check(cid, ok, value, limit, shot, f0, f1, fps, status=None, reason=None):
    """One studio.report.v1 check row; `where` is in seconds on the film's timeline."""
    row = {"id": cid, "kind": "blocker", "status": status or ("pass" if ok else "fail"), "value": value,
           "limit": limit, "where": [{"t0": round(f0 / fps, 3), "t1": round(f1 / fps, 3), "cue": shot}],
           "tool": "numpy"}
    if reason:
        row["reason"] = reason
    return row


def shot_ranges(cuts):
    """{frame_in: frame_out} from studio.cuts.v1: a shot runs from its cut to the frame before the next cut."""
    starts = sorted({int(c["frame"]) for c in cuts.get("cuts", [])} | {0})
    ends = starts[1:] + [int(cuts["frames"])]
    return {s: e - 1 for s, e in zip(starts, ends)}


def axis_side(location, line, on_m):
    """'A' left of the line of action seen from its first point to its second, 'B' right, 'on' within on_m."""
    (ax, ay), (bx, by) = line
    dx, dy = bx - ax, by - ay
    cross = dx * (location[1] - ay) - dy * (location[0] - ax)
    distance = cross / max(math.hypot(dx, dy), 1e-9)
    return "on" if abs(distance) <= on_m else ("A" if distance > 0 else "B")


def depth_png(grid, path):
    """16-bit PNG, larger is farther, normalised between the hits' 1st and 99th percentiles; no hit is 65535."""
    depth = np.array([[np.nan if v is None else float(v) for v in row] for row in grid], dtype=np.float64)
    hit = np.isfinite(depth)
    out = np.full(depth.shape, 65535, dtype=np.uint16)
    if hit.any():
        p1, p99 = np.percentile(depth[hit], [1, 99])
        scaled = np.clip((depth[hit] - p1) / max(p99 - p1, 1e-6), 0.0, 1.0) * 65534.0
        out[hit] = np.round(scaled).astype(np.uint16)
    Image.fromarray(out).save(path)


def check_shot(shot, dumped, ranges, scene, objects, fps):
    """All per-shot checks; returns rows. A missing dump entry fails the shot rather than passing it."""
    sid, rows = shot["id"], []
    f_in, f_out, handles = int(shot["frame_in"]), int(shot["frame_out"]), int(shot.get("handles_frames", 0))
    clip = (f_in - handles, f_out + handles)
    if dumped is None:
        return [check("previs.frame_range", False, "not_measured", "shot in dump", sid, *clip, fps)]
    frames = sorted(dumped.get("frames", []), key=lambda f: f["frame"])
    listed = [f["frame"] for f in frames]
    want = [f_in, ranges[f_in]] if f_in in ranges else None
    marker_ok = any(m["frame"] == f_in and m["camera"] == f"CAM_{sid}" for m in dumped.get("markers", []))
    range_ok = want == [f_in, f_out] and listed == list(range(clip[0], clip[1] + 1)) and marker_ok
    rows.append(check("previs.frame_range", range_ok, {"cut": [f_in, f_out], "dumped": listed[:1] + listed[-1:]},
                      {"cuts_json": want, "clip": list(clip)}, sid, *clip, fps))
    lens_bad = [f["frame"] for f in frames if abs(f["lens_mm"] - shot["lens"]) > THRESHOLDS["lens_tolerance"] * shot["lens"]
                or f.get("sensor_fit") != "HORIZONTAL" or abs(f["sensor_mm"] - THRESHOLDS["sensor_mm"]) > 1e-6]
    rows.append(check("previs.lens", not lens_bad and frames, lens_bad[:5], shot["lens"], sid, *clip, fps))
    heads = [s["head"] for s in shot["subjects"]]
    inside = [all(n in f["boxes"] and f["boxes"][n][0] >= 0 and f["boxes"][n][1] >= 0 and f["boxes"][n][2] <= 1
                  and f["boxes"][n][3] <= 1 for n in heads) for f in frames]
    share = sum(inside) / max(len(inside), 1)
    rows.append(check("previs.frustum", share >= THRESHOLDS["frustum_share"], round(share, 3),
                      THRESHOLDS["frustum_share"], sid, *clip, fps))
    band = shot.get("headroom", THRESHOLDS["headroom"].get(shot["size"], "unknown"))
    if band is None:
        rows.append(check("previs.headroom", True, None, None, sid, *clip, fps, status="not_applicable",
                          reason="the card's size is ECU: no headroom is framed"))
    else:
        gaps = [min(f["boxes"][n][1] for n in heads) for f in frames if all(n in f["boxes"] for n in heads)]
        ok = band != "unknown" and gaps and band[0] <= min(gaps) and max(gaps) <= band[1]
        rows.append(check("previs.headroom", ok, gaps and [round(min(gaps), 3), round(max(gaps), 3)], band,
                          sid, *clip, fps))
    size_band = shot.get("size_band", THRESHOLDS["size"].get(shot["size"]))
    bodies = [s["body"] for s in shot["subjects"]]
    shares = [max(f["boxes"][n][3] - f["boxes"][n][1] for n in bodies) for f in frames
              if all(n in f["boxes"] for n in bodies)]
    ok = size_band is not None and shares and size_band[0] <= float(np.median(shares)) <= size_band[1]
    rows.append(check("previs.size", ok, shares and round(float(np.median(shares)), 3), size_band, sid, *clip, fps))
    contacts = {frozenset(c) for c in shot.get("contacts", [])}
    hits = [[k, a, b, n] for k, pairs in dumped.get("overlaps", {}).items() for a, b, n in pairs
            if n > 0 and frozenset((a, b)) not in contacts]
    rows.append(check("previs.overlap", not hits and len(dumped.get("overlaps", {})) >= 3, hits[:5],
                      "0 outside contacts, 3 frames sampled", sid, *clip, fps))
    grounded = [o["name"] for o in objects if o.get("grounded")]
    floor = scene.get("floor_z", 0.0)
    off = [[f["frame"], n, round(z, 3)] for f in frames for n, z in f.get("ground", {}).items()
           if n in grounded and abs(z - floor) > THRESHOLDS["ground_m"]]
    rows.append(check("previs.ground", not off, off[:5], THRESHOLDS["ground_m"], sid, *clip, fps))
    stuck = [f["frame"] for f in frames if f.get("camera_inside", True)]
    rows.append(check("previs.camera_clear", not stuck, stuck[:5], 0, sid, *clip, fps))
    sides = {axis_side(np.array(f["matrix_world"], dtype=float).reshape(4, 4)[:3, 3], scene["line_of_action"],
                       THRESHOLDS["axis_on_m"]) for f in frames}
    rows.append(check("previs.axis", sides == {shot["axis_side"]}, sorted(sides), shot["axis_side"], sid, *clip, fps))
    return rows


def main(argv):
    shots_path, dump_path, cuts_path, out = argv[:4]
    plan, dump, cuts = (json.load(open(p)) for p in (shots_path, dump_path, cuts_path))
    fps, ranges = plan.get("fps", 24), shot_ranges(cuts)
    objects = plan.get("objects", [])
    rows, names_bad = [], []
    for obj in dump.get("objects", []):
        prefix = next((p for p in THRESHOLDS["prefixes"] if obj["name"].startswith(p)), None)
        if prefix is None or obj.get("collection") != THRESHOLDS["prefixes"][prefix]:
            names_bad.append(obj["name"])
    rows.append(check("previs.names", not names_bad and dump.get("objects"), names_bad[:10], "prefix and collection",
                      "all", 0, 0, fps))
    by_id = {s["id"]: s for s in dump.get("shots", [])}
    os.makedirs(os.path.join(out, "camera"), exist_ok=True)
    os.makedirs(os.path.join(out, "depth"), exist_ok=True)
    for shot in plan["shots"]:
        dumped = by_id.get(shot["id"])
        rows += check_shot(shot, dumped, ranges, plan["scenes"][shot["scene"]], objects, fps)
        if dumped:
            with open(os.path.join(out, "camera", f"{shot['id']}.json"), "w") as handle:
                json.dump({"schema": "studio.camera.v1", "shot": shot["id"], "fps": fps, "frames": [
                    {k: f[k] for k in ("frame", "lens_mm", "sensor_mm", "matrix_world", "shift", "focus_m", "boxes")}
                    for f in dumped["frames"]]}, handle)
            for frame, grid in dumped.get("depth", {}).items():
                depth_png(grid, os.path.join(out, "depth", f"{shot['id']}_f{int(frame):04d}.png"))
    failed = sorted({r["id"] for r in rows if r["status"] == "fail"})
    canonical = json.dumps(THRESHOLDS, sort_keys=True, separators=(",", ":")).encode()
    report = {"schema": "studio.report.v1", "kind": "previs",
              "inputs": {os.path.basename(p): sha_file(p) for p in (shots_path, dump_path, cuts_path)},
              "code_digest": sha_file(__file__), "thresholds": THRESHOLDS,
              "thresholds_sha256": hashlib.sha256(canonical).hexdigest(), "checks": rows,
              "blockers_failed": failed, "warnings_raised": [], "verdict": "fail" if failed else "pass"}
    with open(os.path.join(out, "report.json"), "w") as handle:
        json.dump(report, handle, indent=1)
    print(json.dumps({"verdict": report["verdict"], "blockers_failed": failed}))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
