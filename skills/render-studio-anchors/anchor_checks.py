"""Anchor-frame checks with numpy and Pillow only, so they run in sandbox.run (runtime python) on every image.

    python anchor_checks.py S11_check.json

Compares each anchor with the frame it was made from (a previs or lit-clay frame, or the board) and the shot's
anchors with each other, then writes out/report.json, a studio.report.v1 envelope. Untested template: run it on the
tutorial anchors and a deliberately shifted anchor before trusting the thresholds, which are starting values. Exits 1 when a blocker fails.

Anchors sit at the clip's ends, not the cut's: clip in = frame_in - handles_frames, clip out = frame_out +
handles_frames (the card's field; 0 on route A), and a middle anchor at t sits at round(clip_in + t x clip length).
"""
import hashlib
import json
import math
import os
import sys

import numpy as np
from PIL import Image

THRESHOLDS = {"work_width": 512, "edge_top_source": 0.10, "edge_top_anchor": 0.15, "edge_radius_px": 3,
              "edge_recall_min": 0.60, "edge_floor": 0.25, "aspect_tolerance": 0.005, "pair_luma": 0.03, "pair_hue_deg": 10.0,
              "clay_saturation": 0.06, "clay_share_max": 0.50, "hue_min_saturation": 0.15}


def sha_file(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def check(cid, ok, value, limit, cue, kind="blocker", status=None):
    return {"id": cid, "kind": kind, "status": status or ("pass" if ok else "fail"), "value": value, "limit": limit,
            "where": [{"t0": 0, "t1": 0, "cue": cue}], "tool": "numpy"}


def grey(path, width):
    image = Image.open(path).convert("L")
    height = round(image.height * width / image.width)
    return np.asarray(image.resize((width, height), Image.LANCZOS), dtype=np.float32) / 255.0


def edges(y, top_share):
    """Sobel magnitude, kept where it is in the strongest top_share of the frame and above a floor, so a flat clay
    frame does not count every pixel as an edge."""
    p = np.pad(y, 1, mode="edge")
    gx = (p[:-2, 2:] + 2 * p[1:-1, 2:] + p[2:, 2:]) - (p[:-2, :-2] + 2 * p[1:-1, :-2] + p[2:, :-2])
    gy = (p[2:, :-2] + 2 * p[2:, 1:-1] + p[2:, 2:]) - (p[:-2, :-2] + 2 * p[:-2, 1:-1] + p[:-2, 2:])
    magnitude = np.hypot(gx, gy)
    return magnitude >= max(float(np.quantile(magnitude, 1.0 - top_share)), THRESHOLDS["edge_floor"])


def dilate(mask, radius):
    out = mask.copy()
    for _ in range(radius):
        out = out | np.roll(out, 1, 0) | np.roll(out, -1, 0) | np.roll(out, 1, 1) | np.roll(out, -1, 1)
    return out


def edge_recall(source, anchor):
    """Share of the source's strong edges that the anchor also has within a few pixels: silhouettes, horizon and
    object positions survive a restyle; new texture does not count against it."""
    width = THRESHOLDS["work_width"]
    a, b = grey(source, width), grey(anchor, width)
    h = min(a.shape[0], b.shape[0])
    src, anc = edges(a[:h], THRESHOLDS["edge_top_source"]), edges(b[:h], THRESHOLDS["edge_top_anchor"])
    return float((src & dilate(anc, THRESHOLDS["edge_radius_px"])).sum() / max(src.sum(), 1))


def tone(path):
    """Median luma (0..1) and circular mean hue in degrees over saturated pixels."""
    hsv = np.asarray(Image.open(path).convert("RGB").convert("HSV"), dtype=np.float32) / 255.0
    rgb = np.asarray(Image.open(path).convert("RGB"), dtype=np.float32) / 255.0
    y = rgb[..., 0] * 0.2126 + rgb[..., 1] * 0.7152 + rgb[..., 2] * 0.0722
    keep = hsv[..., 1] > THRESHOLDS["hue_min_saturation"]
    angles = hsv[..., 0][keep] * 2 * math.pi
    hue = math.degrees(math.atan2(np.sin(angles).mean(), np.cos(angles).mean())) % 360 if angles.size else None
    return float(np.median(y)), hue


def clay_share(path, box):
    """Share of low-saturation pixels inside a subject box (0..1 coordinates): grey clay that survived the restyle."""
    image = Image.open(path).convert("RGB")
    x0, y0, x1, y1 = (round(v * s) for v, s in zip(box, (image.width, image.height) * 2))
    hsv = np.asarray(image.crop((x0, y0, max(x1, x0 + 1), max(y1, y0 + 1))).convert("HSV"), dtype=np.float32)
    return float((hsv[..., 1] / 255.0 < THRESHOLDS["clay_saturation"]).mean())


def main(argv):
    spec_path = argv[0]
    spec = json.load(open(spec_path))
    sid, handles = spec["shot"], int(spec.get("handles_frames", 0))
    f_in, f_out = spec["frame_in"] - handles, spec["frame_out"] + handles
    width, height = spec["size"]
    checks, inputs = [], {os.path.basename(spec_path): sha_file(spec_path)}
    roles = {}
    for anchor in spec["anchors"]:
        role, path, source = anchor["role"], anchor["path"], anchor["source"]
        cue = f"{sid}:{role}" + (f"@{anchor['t']:.2f}" if role == "mid" else "")
        inputs[os.path.basename(path)], inputs[os.path.basename(source)] = sha_file(path), sha_file(source)
        roles.setdefault(role, []).append(anchor)
        with Image.open(path) as a, Image.open(source) as s:
            aspect_ok = abs(a.width / a.height - s.width / s.height) <= THRESHOLDS["aspect_tolerance"] * s.width / s.height
            checks.append(check("anchor.size", a.size == (width, height) and aspect_ok, list(a.size), [width, height],
                                cue))
        want = {"first": f_in, "last": f_out}.get(role)
        if role == "mid":
            t = anchor["t"]
            want = round(f_in + t * (f_out - f_in)) if 0 < t < 1 else None
        checks.append(check("anchor.frames", want is not None and anchor["source_frame"] == want,
                            anchor["source_frame"], want, cue))
        recall = edge_recall(source, path)
        checks.append(check("anchor.edges", recall >= THRESHOLDS["edge_recall_min"], round(recall, 3),
                            THRESHOLDS["edge_recall_min"], cue))
        for name, box in anchor.get("subject_boxes", {}).items():
            share = clay_share(path, box)
            checks.append(check("anchor.clay", share <= THRESHOLDS["clay_share_max"], round(share, 3),
                                THRESHOLDS["clay_share_max"], f"{cue}:{name}", kind="warning"))
    counts_ok = len(roles.get("first", [])) == 1 and len(roles.get("last", [])) == 1 and len(roles.get("mid", [])) <= 1
    checks.append(check("anchor.frames", counts_ok, {r: len(v) for r, v in roles.items()}, "1 first, 1 last, 0-1 mid",
                        sid))
    if counts_ok:
        (l1, h1), (l2, h2) = tone(roles["first"][0]["path"]), tone(roles["last"][0]["path"])
        if spec.get("light_change"):
            checks.append(check("anchor.pair", True, None, None, sid, status="not_applicable"))
            checks[-1]["reason"] = f"the card declares a light change: {spec['light_change']}"
        else:
            dh = None if h1 is None or h2 is None else abs((h1 - h2 + 180) % 360 - 180)
            ok = abs(l1 - l2) <= THRESHOLDS["pair_luma"] and (dh is None or dh <= THRESHOLDS["pair_hue_deg"])
            checks.append(check("anchor.pair", ok, {"luma": round(abs(l1 - l2), 3), "hue_deg": dh and round(dh, 1)},
                                [THRESHOLDS["pair_luma"], THRESHOLDS["pair_hue_deg"]], sid))
    failed = sorted({c["id"] for c in checks if c["kind"] == "blocker" and c["status"] == "fail"})
    warned = [{"id": c["id"], "cue": c["where"][0]["cue"]} for c in checks
              if c["kind"] == "warning" and c["status"] == "fail"]
    canonical = json.dumps(THRESHOLDS, sort_keys=True, separators=(",", ":")).encode()
    report = {"schema": "studio.report.v1", "kind": "anchors", "inputs": inputs,
              "code_digest": sha_file(__file__), "thresholds": THRESHOLDS,
              "thresholds_sha256": hashlib.sha256(canonical).hexdigest(), "checks": checks,
              "blockers_failed": failed, "warnings_raised": warned, "verdict": "fail" if failed else "pass"}
    os.makedirs("out", exist_ok=True)
    with open(os.path.join("out", "report.json"), "w") as handle:
        json.dump(report, handle, indent=1)
    print(json.dumps({"verdict": report["verdict"], "blockers_failed": failed, "warnings": warned}))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
