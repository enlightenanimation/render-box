"""Asset and matte gates: every asset.* and matte.* check id, decided from the numbers your Blender dump wrote.

    /opt/tools/venv/bin/python asset_checks.py asset parts.json out/asset_dump.json out/gltf_validate.txt out
    /opt/tools/venv/bin/python asset_checks.py matte brief.json out/matte_dump.json camera.json out

numpy and stdlib only; it never imports bpy (a file that does is GPL and never lives in this repository, so the
measuring dump stays your own script in the world). Writes out/report.json (studio.report.v1) and exits 1 when a
blocker fails. Untested template: run it on the tutorial asset and matte, and on one planted fault per id, before
trusting the limits, which are starting values.

asset_dump (studio.asset_dump.v1): {"objects": [{"name", "parent", "signed_volume", "open_edges", "dims_m", "tris"}],
  "bones": [name], "shape_keys": {object: [name]},
  "sweep": [{"prop", "value", "overlaps": [[a, b, triangle_pairs]]}],
  "reimport": {"objects": [{"name", "tris", "dims_m"}], "bones": [name]}}
matte_dump (studio.matte_dump.v1): {"resolution": [w, h],
  "projection": {"frame", "lens_mm", "sensor_mm", "matrix_world": [16, row-major], "shift": [x, y]},
  "path": [{"frame", "location": [x, y, z], "lens_mm", "holes", "samples", "distance": {layer object: m}}]}
camera.json is previs's studio.camera.v1 for the shot the brief names.
"""
import hashlib
import json
import math
import os
import re
import sys

import numpy as np

THRESHOLDS = {"dims_share": 0.02, "reimport_mm": 1.0, "sweep_steps": [0.0, 0.25, 0.5, 0.75, 1.0],
              "horizon_px": 2.0, "vanishing_share_of_width": 0.01, "no_overlap_gap_px": 4.0, "stretch_max": 2.5}


def sha_file(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def check(cid, ok, value, limit, cue, status=None, reason=None):
    row = {"id": cid, "kind": "blocker", "status": status or ("pass" if ok else "fail"), "value": value,
           "limit": limit, "where": [{"t0": 0, "t1": 0, "cue": cue}], "tool": "numpy"}
    if reason:
        row["reason"] = reason
    return row


def asset_rows(parts, dump, validate_text):
    """Names, volume, manifold, dims, triangles, bones, shapes, joint sweep, re-import and the glTF validator."""
    rows, aid = [], parts["asset"]
    got = {o["name"]: o for o in dump.get("objects", [])}
    want = {p["name"]: p for p in parts["parts"]}
    wrong = sorted(n for n in set(want) | set(got) if n not in got or n not in want
                   or got[n].get("parent") != want[n].get("parent"))
    rows.append(check("asset.names", not wrong, wrong[:10], "objects and parents equal parts.json", aid))
    closed = [n for n, p in want.items() if p.get("closed") and n in got]
    neg = [[n, got[n]["signed_volume"]] for n in closed if got[n]["signed_volume"] <= 0]
    rows.append(check("asset.signed_volume", not neg and closed, neg, "> 0 on closed parts", aid))
    open_edges = [[n, got[n]["open_edges"]] for n in closed if got[n]["open_edges"] > 0]
    rows.append(check("asset.manifold", not open_edges and closed, open_edges, 0, aid))
    off = [[n, got[n]["dims_m"]] for n, p in want.items() if "dims_m" in p and n in got
           and any(abs(g - w) > THRESHOLDS["dims_share"] * w for g, w in zip(sorted(got[n]["dims_m"]), sorted(p["dims_m"])))]
    rows.append(check("asset.dims", not off, off, THRESHOLDS["dims_share"], aid))
    tris = sum(o["tris"] for o in got.values())
    rows.append(check("asset.tris", tris <= parts["tri_budget"], tris, parts["tri_budget"], aid))
    missing_bones = sorted(set(parts.get("bones", [])) - set(dump.get("bones", [])))
    rows.append(check("asset.bones", not missing_bones, missing_bones, parts.get("bones", []), aid))
    have = dump.get("shape_keys", {})
    missing_shapes = [[o, k] for o, keys in parts.get("shape_keys", {}).items() for k in keys
                      if k not in have.get(o, [])]
    rows.append(check("asset.shapes", not missing_shapes, missing_shapes, "every declared key", aid))
    contacts = {frozenset(c) for c in parts.get("contacts", [])}
    hits, missing_steps = [], []
    for joint in parts.get("joints", []):
        steps = {round(s["value"], 3): s for s in dump.get("sweep", []) if s["prop"] == joint["prop"]}
        for step in THRESHOLDS["sweep_steps"]:
            entry = steps.get(round(joint["min"] + step * (joint["max"] - joint["min"]), 3))
            if entry is None:
                missing_steps.append([joint["prop"], step])
                continue
            hits += [[joint["prop"], step, a, b] for a, b, n in entry["overlaps"]
                     if n > 0 and frozenset((a, b)) not in contacts]
    rows.append(check("asset.joint_sweep", not hits and not missing_steps, {"hits": hits[:5], "missing": missing_steps},
                      THRESHOLDS["sweep_steps"], aid))
    back = {o["name"]: o for o in dump.get("reimport", {}).get("objects", [])}
    lost = sorted(set(got) ^ set(back))
    tri_diff = [n for n in got if n in back and got[n]["tris"] != back[n]["tris"]]
    size_diff = [n for n in got if n in back and max(abs(a - b) for a, b in zip(got[n]["dims_m"], back[n]["dims_m"]))
                 > THRESHOLDS["reimport_mm"] / 1000.0]
    bones_lost = sorted(set(dump.get("bones", [])) - set(dump.get("reimport", {}).get("bones", [])))
    ok = back and not (lost or tri_diff or size_diff or bones_lost)
    rows.append(check("asset.glb_reimport", ok, {"names": lost, "tris": tri_diff, "sizes": size_diff,
                                                 "bones": bones_lost}, "same names, tris and bones; 1 mm", aid))
    if validate_text is None or validate_text.startswith("not_measured"):
        rows.append(check("asset.gltf_validate", False, "not_measured", "0 errors", aid))
    else:
        exit_ok = re.search(r"^exit=0$", validate_text, re.MULTILINE) is not None
        errors = [line for line in validate_text.splitlines() if re.search(r"\berror", line, re.IGNORECASE)
                  and not re.search(r"\b0 errors?\b", line, re.IGNORECASE)]
        rows.append(check("asset.gltf_validate", exit_ok and not errors, errors[:5], "0 errors", aid))
    return rows


def project(matrix, lens_mm, sensor_mm, shift, size, direction):
    """Pixel (x right, y down) of a world direction through a Blender camera (looks down local -Z, sensor fit
    horizontal), or None when it points behind the camera."""
    m = np.array(matrix, dtype=float).reshape(4, 4)[:3, :3]
    axes = m / np.linalg.norm(m, axis=0)
    c = axes.T @ np.asarray(direction, dtype=float)
    if c[2] >= -1e-9:
        return None
    w, h = size
    f_px = lens_mm / sensor_mm * w
    return [w / 2 + f_px * c[0] / -c[2] + shift[0] * w, h / 2 - f_px * c[1] / -c[2] - shift[1] * w]


def geometry(cam, size):
    """Horizon row and the vanishing points of world X and Y (the one in front of the camera)."""
    m = np.array(cam["matrix_world"], dtype=float).reshape(4, 4)[:3, :3]
    forward = -m[:, 2]
    level = np.array([forward[0], forward[1], 0.0])
    args = (cam["matrix_world"], cam["lens_mm"], cam["sensor_mm"], cam.get("shift", [0, 0]), size)
    horizon = project(*args, level / max(np.linalg.norm(level), 1e-9))
    vps = {}
    for name, axis in (("x", [1.0, 0.0, 0.0]), ("y", [0.0, 1.0, 0.0])):
        vps[name] = project(*args, axis) or project(*args, [-v for v in axis])
    return (horizon[1] if horizon else None), vps


def matte_rows(brief, dump, camera):
    rows, mid = [], brief["id"]
    size = brief["resolution"]
    previs_cam = next((f for f in camera["frames"] if f["frame"] == brief["projection_frame"]), None)
    found = {"previs": geometry(previs_cam, size) if previs_cam else (None, {}),
             "projection": geometry(dump["projection"], size)}
    h_err = [abs(row - brief["horizon_row_px"]) if row is not None else None for row, _ in found.values()]
    rows.append(check("matte.horizon", None not in h_err and max(h_err) <= THRESHOLDS["horizon_px"],
                      h_err, THRESHOLDS["horizon_px"], mid))
    limit = THRESHOLDS["vanishing_share_of_width"] * size[0]
    v_err = []
    for _, vps in found.values():
        for axis, want in brief["vanishing_px"].items():
            got = vps.get(axis)
            v_err.append(None if got is None else round(math.hypot(got[0] - want[0], got[1] - want[1]), 1))
    rows.append(check("matte.vanishing", v_err and None not in v_err and max(v_err) <= limit, v_err, limit, mid))
    proj = dump["projection"]
    origin = np.array(proj["matrix_world"], dtype=float).reshape(4, 4)[:3, 3]
    travel = max((float(np.linalg.norm(np.array(p["location"]) - origin)) for p in dump["path"]), default=0.0)
    f_px = proj["lens_mm"] / proj["sensor_mm"] * size[0]
    layers = sorted(brief["layers"], key=lambda layer: layer["depth_m"])
    tears = []
    for near, far in zip(layers, layers[1:]):
        inv_far = 0.0 if far.get("infinite") else 1.0 / far["depth_m"]
        gap = f_px * travel * (1.0 / near["depth_m"] - inv_far)
        allowed = near.get("overlap_px", 0) or THRESHOLDS["no_overlap_gap_px"]
        if gap > allowed:
            tears.append([near["object"], round(gap, 1), allowed])
    rows.append(check("matte.tear_gap", not tears, {"travel_m": round(travel, 4), "f_px": round(f_px, 1),
                                                    "fails": tears}, "gap <= overlap_px", mid))
    holes = [[p["frame"], p["holes"]] for p in dump["path"] if p["holes"] > 0]
    rows.append(check("matte.holes", not holes and dump["path"], holes[:10], 0, mid))
    worst = 0.0
    for p in dump["path"]:
        for layer in layers:
            shot_d = p["distance"].get(layer["object"])
            if shot_d:
                worst = max(worst, (layer["depth_m"] / shot_d) * (p["lens_mm"] / proj["lens_mm"]))
    rows.append(check("matte.stretch", 0 < worst <= THRESHOLDS["stretch_max"], round(worst, 3),
                      THRESHOLDS["stretch_max"], mid))
    return rows


def main(argv):
    mode, spec_path, dump_path, third, out = argv[:5]
    spec, dump = json.load(open(spec_path)), json.load(open(dump_path))
    inputs = {os.path.basename(spec_path): sha_file(spec_path), os.path.basename(dump_path): sha_file(dump_path)}
    if mode == "asset":
        text = open(third).read() if os.path.exists(third) else None
        if text is not None:
            inputs[os.path.basename(third)] = sha_file(third)
        rows = asset_rows(spec, dump, text)
    elif mode == "matte":
        inputs[os.path.basename(third)] = sha_file(third)
        rows = matte_rows(spec, dump, json.load(open(third)))
    else:
        print(f"unknown mode {mode!r}: asset or matte", file=sys.stderr)
        return 2
    failed = sorted({r["id"] for r in rows if r["status"] == "fail"})
    canonical = json.dumps(THRESHOLDS, sort_keys=True, separators=(",", ":")).encode()
    report = {"schema": "studio.report.v1", "kind": mode, "inputs": inputs, "code_digest": sha_file(__file__),
              "thresholds": THRESHOLDS, "thresholds_sha256": hashlib.sha256(canonical).hexdigest(), "checks": rows,
              "blockers_failed": failed, "warnings_raised": [], "verdict": "fail" if failed else "pass"}
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "report.json"), "w") as handle:
        json.dump(report, handle, indent=1)
    print(json.dumps({"verdict": report["verdict"], "blockers_failed": failed}))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
