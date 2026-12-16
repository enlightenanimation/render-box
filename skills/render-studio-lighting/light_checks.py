"""Lighting gate: every light.* check id, decided from your Blender dump's numbers and its display frames.

    /opt/tools/venv/bin/python light_checks.py lighting.json out/light_dump.json out

numpy and Pillow only; it never imports bpy (a file that does is GPL and never lives in this repository, so the
rendering and masking stays your own measure_light.py in the world). Writes out/report.json (studio.report.v1) and
exits 1 when a blocker fails. Untested template: run it on the tutorial's lit shots and on one planted fault per id
(fill doubled, a clipped lamp, exposure up a stop) before trusting the limits, which are starting values.

light_dump (studio.light_dump.v1), per shot and probe frame, scene-linear luminance on clay of albedo 0.40 inside the
subject mask your dump made with scene.ray_cast:
  {"shots": [{"id", "frames": [{"frame", "key_subject", "fill_subject", "key_side", "shadow_side",
                                "shade_emission": {object: strength}, "practical_boxes": [[x0, y0, x1, y1]]}]}]}
key_subject and fill_subject come from key-alone and fill-alone renders; key_side and shadow_side are the subject's
90th and 10th percentile with all lights on. Display frames (AgX, 480x270) sit beside it: out/png/<id>_f<frame>.png
at 64 samples and out/png16/<id>_f<frame>.png at 16 samples. Boxes are 0..1 with y down.
"""
import hashlib
import json
import os
import sys

import numpy as np
from PIL import Image

THRESHOLDS = {"blown_level": 254, "blown_share": 0.001, "halo_px": 8, "noise_bias": 0.01}


def sha_file(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def check(cid, ok, value, limit, shot, frame, fps, status=None, reason=None):
    row = {"id": cid, "kind": "blocker", "status": status or ("pass" if ok else "fail"), "value": value,
           "limit": limit, "where": [{"t0": round(frame / fps, 3), "t1": round(frame / fps, 3), "cue": f"{shot}:f{frame}"}],
           "tool": "numpy"}
    if reason:
        row["reason"] = reason
    return row


def inside(value, band):
    return value is not None and band[0] <= value <= band[1]


def display(path):
    """RGB 0..255 and Rec. 709 luma 0..1 of a display-referred PNG."""
    rgb = np.asarray(Image.open(path).convert("RGB"), dtype=np.float64)
    return rgb, (rgb[..., 0] * 0.2126 + rgb[..., 1] * 0.7152 + rgb[..., 2] * 0.0722) / 255.0


def blown_share(rgb, boxes):
    """Share of pixels with any channel at the blown level, outside a halo around each practical's box."""
    h, w = rgb.shape[:2]
    keep = np.ones((h, w), dtype=bool)
    halo = THRESHOLDS["halo_px"]
    for x0, y0, x1, y1 in boxes:
        keep[max(0, int(y0 * h) - halo):min(h, int(np.ceil(y1 * h)) + halo),
             max(0, int(x0 * w) - halo):min(w, int(np.ceil(x1 * w)) + halo)] = False
    blown = (rgb.max(axis=2) >= THRESHOLDS["blown_level"]) & keep
    return float(blown.sum() / max(keep.sum(), 1))


def shot_rows(plan, dumped, out, fps):
    sid, rows = plan["id"], []
    probes = {f["frame"]: f for f in (dumped or {}).get("frames", [])}
    for frame in plan["frames"]:
        probe = probes.get(frame)
        png = os.path.join(out, "png", f"{sid}_f{frame:04d}.png")
        png16 = os.path.join(out, "png16", f"{sid}_f{frame:04d}.png")
        if probe is None or not os.path.exists(png) or not os.path.exists(png16):
            rows.append(check("light.key_fill", False, "not_measured", "probe in dump and both PNGs", sid, frame, fps))
            continue
        ratio = probe["key_subject"] / probe["fill_subject"] if probe["fill_subject"] > 0 else None
        rows.append(check("light.key_fill", inside(ratio, plan["ratio_band"]), ratio and round(ratio, 2),
                          plan["ratio_band"], sid, frame, fps))
        rows.append(check("light.key_level", inside(probe["key_side"], plan["key_level"]), probe["key_side"],
                          plan["key_level"], sid, frame, fps))
        rows.append(check("light.shadow_level", inside(probe["shadow_side"], plan["shadow_level"]),
                          probe["shadow_side"], plan["shadow_level"], sid, frame, fps))
        emissions = probe.get("shade_emission", {})
        wrong = {n: emissions.get(n) for n in plan.get("practical_shades", []) if not inside(emissions.get(n), plan["emission"])}
        if plan.get("practical_shades"):
            rows.append(check("light.practical_emission", not wrong, wrong, plan["emission"], sid, frame, fps))
        else:
            rows.append(check("light.practical_emission", True, None, None, sid, frame, fps, status="not_applicable",
                              reason="no practical in this shot"))
        rgb, luma = display(png)
        share = blown_share(rgb, probe.get("practical_boxes", []))
        rows.append(check("light.blown", share <= THRESHOLDS["blown_share"], round(share, 5),
                          THRESHOLDS["blown_share"], sid, frame, fps))
        mean = float(luma.mean())
        rows.append(check("light.display_mean", inside(mean, plan["display_mean"]), round(mean, 3),
                          plan["display_mean"], sid, frame, fps))
        p1 = float(np.percentile(luma, 1))
        if plan.get("crushed_ok"):
            rows.append(check("light.black_floor", True, round(p1, 4), None, sid, frame, fps, status="not_applicable",
                              reason="the card declares crushed blacks"))
        else:
            rows.append(check("light.black_floor", p1 >= plan["p1_min"], round(p1, 4), plan["p1_min"], sid, frame, fps))
        bias = abs(float(display(png16)[1].mean()) - mean)
        rows.append(check("light.noise_bias", bias <= THRESHOLDS["noise_bias"], round(bias, 4),
                          THRESHOLDS["noise_bias"], sid, frame, fps))
    return rows


def main(argv):
    plan_path, dump_path, out = argv[:3]
    plan, dump = json.load(open(plan_path)), json.load(open(dump_path))
    fps = plan.get("fps", 24)
    by_id = {s["id"]: s for s in dump.get("shots", [])}
    rows = []
    for shot in plan["shots"]:
        rows += shot_rows(shot, by_id.get(shot["id"]), out, fps)
    failed = sorted({r["id"] for r in rows if r["status"] == "fail"})
    canonical = json.dumps(THRESHOLDS, sort_keys=True, separators=(",", ":")).encode()
    report = {"schema": "studio.report.v1", "kind": "lighting",
              "inputs": {os.path.basename(p): sha_file(p) for p in (plan_path, dump_path)},
              "code_digest": sha_file(__file__), "thresholds": THRESHOLDS,
              "thresholds_sha256": hashlib.sha256(canonical).hexdigest(), "checks": rows,
              "blockers_failed": failed, "warnings_raised": [], "verdict": "fail" if failed else "pass"}
    with open(os.path.join(out, "report.json"), "w") as handle:
        json.dump(report, handle, indent=1)
    print(json.dumps({"verdict": report["verdict"], "blockers_failed": failed}))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
