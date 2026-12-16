"""Inspect rigid contact depths at recorded states. Local, read only. See contact_depth.md."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
from zipfile import ZipFile, BadZipFile

import mujoco as mj
import numpy as np


def require(ok, message):
    if not ok:
        raise ValueError(message)


def file_hash(path, digest=None):
    digest = sha256() if digest is None else digest
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_trace(path):
    with ZipFile(path) as archive:
        entries = archive.infolist()
        require(len(entries) <= 16 and sum(f.file_size for f in entries) <= 128 << 20,
                "Use a small trace (at most 128 MiB unpacked)")
        require(len({f.filename for f in entries}) == len(entries), "Duplicate trace entries")
    with np.load(path, allow_pickle=False) as z:
        require({"row_id", "qpos", "qvel", "t"} <= set(z.files), "Missing required trace arrays")
        a = {key: z[key] for key in z.files}
    t, q, v, ids = (a[x] for x in ("t", "qpos", "qvel", "row_id"))
    require(q.ndim == v.ndim == 3 and q.shape[:2] == v.shape[:2], "Expected [row,sample,coordinate] states")
    n, samples = q.shape[:2]
    require(n and samples and t.shape == (samples,) and ids.shape == (n,), "Row or sample count mismatch")
    require(ids.dtype.kind == "U" and all(s.strip() for s in ids) and len(set(ids)) == n, "Invalid row IDs")
    require(all(x.dtype.kind == "f" and np.isfinite(x).all() for x in (t, q, v)), "Invalid saved states")
    require(t[0] >= 0 and np.all(np.diff(t) > 0), "Expected increasing elapsed seconds")
    if "diverged" in a:
        flags = a["diverged"]
        require(flags.shape == (n,) and flags.dtype.kind == "b" and not flags.any(), "Invalid or diverged rows")
    return a


def binding(report, measures, arrays, model_id, trace_id):
    """Match optional file digests, never assume an authenticated run or asset bundle."""
    if report is None:
        require(measures is None, "Measures need the corresponding run report")
        return "unverified"
    obj = json.loads(report.read_bytes())
    require(isinstance(obj, dict) and isinstance(obj.get("model"), dict)
            and obj["model"].get("sha256") == model_id, "Root model hash mismatch")
    require((obj.get("rows"), obj.get("samples")) == arrays["qpos"].shape[:2], "Report dimensions mismatch")
    if obj.get("op") == "physics.measure":
        require(measures is None and isinstance(obj.get("trace"), dict) and obj["trace"].get("sha256") == trace_id,
                "Expected the matching measurement trace and no measures argument")
        return "root_and_trace_hashes_match"
    require(obj.get("op") in ("physics.run", "physics.batch") and measures is not None,
            "A run or batch report needs its original measures file")
    # Same array order, metadata, C layout and trailing measures bytes as worker/physics.py.
    digest = sha256()
    for key, value in sorted(arrays.items()):
        a = np.ascontiguousarray(value)
        digest.update(f"{key}|{a.dtype.str}|{a.shape}|".encode())
        digest.update(a.tobytes())
    require(obj.get("output_hash") == file_hash(measures, digest), "Trace arrays or measures hash mismatch")
    return "root_and_run_output_hashes_match"


def describe(model, geom):
    body = int(model.geom_bodyid[geom])
    return {"geom_id": geom, "geom": model.geom(geom).name, "body_id": body, "body": model.body(body).name}


def measure_row(model, selected, times, qpos, qvel, tolerance):
    data = mj.MjData(model)
    pairs = {}
    row = {"penetrating_samples": 0, "above_tolerance_samples": 0, "peak_m": 0.0, "peak_s": None}
    for k, seconds in enumerate(times):
        mj.mj_resetData(model, data)
        data.time = float(seconds)
        data.qpos[:] = qpos[k]
        data.qvel[:] = qvel[k]
        mj.mj_fwdPosition(model, data)
        require(not data.warning.number.any(), "MuJoCo warned during position replay")
        depths = {}
        for contact in data.contact:
            a, b = sorted(map(int, contact.geom))
            distance = float(contact.dist)
            require(a >= 0 and b < model.ngeom and math.isfinite(distance), "Invalid rigid contact")
            if distance < 0 and (a in selected or b in selected):
                depths[a, b] = max(-distance, depths.get((a, b), 0.0))
        # A manifold can contain many points. Count each sample once per pair and once per row.
        peak = max(depths.values(), default=0.0)
        row["penetrating_samples"] += int(peak > 0)
        row["above_tolerance_samples"] += int(peak > tolerance)
        if peak > row["peak_m"]:
            row.update(peak_m=peak, peak_s=float(seconds))
        for key, depth in depths.items():
            if key not in pairs:
                require(len(pairs) < 4096, "Too many distinct pairs in one row")
                pairs[key] = {"members": [describe(model, g) for g in key], "first_s": float(seconds),
                              "penetrating_samples": 0, "above_tolerance_samples": 0, "peak_m": 0.0}
            pair = pairs[key]
            pair["last_s"] = float(seconds)
            pair["penetrating_samples"] += 1
            pair["above_tolerance_samples"] += int(depth > tolerance)
            if depth > pair["peak_m"]:
                pair.update(peak_m=depth, peak_s=float(seconds))
    return {**row, "pairs": [pairs[key] for key in sorted(pairs)]}


def inspect(model_path: Path, trace_path: Path, *, body=None, geom=None, tolerance_m=0.0,
            report=None, measures=None, row_id=None):
    require(bool(body) != bool(geom), "Choose one named body or geom")
    require(math.isfinite(tolerance_m) and tolerance_m >= 0, "Expected nonnegative finite tolerance_m")
    model_id = file_hash(model_path)
    trace_id = file_hash(trace_path)
    arrays = read_trace(trace_path)
    proof = binding(report, measures, arrays, model_id, trace_id)
    model = mj.MjModel.from_xml_path(str(model_path))
    require(not (model.nmocap or model.nflex or model.nplugin), "Requires a rigid model without mocap or plugins")
    require(not (model.opt.disableflags & int(mj.mjtDisableBit.mjDSBL_CONTACT)), "Contact detection is disabled")
    q, v = arrays["qpos"], arrays["qvel"]
    require(q.shape[2] == model.nq and v.shape[2] == model.nv, "Model and trace coordinate counts differ")
    require(row_id is not None or len(q) <= 256, "Select a single row for large batches")
    for joint, start in zip(model.jnt_type, model.jnt_qposadr):
        if int(joint) in (int(mj.mjtJoint.mjJNT_FREE), int(mj.mjtJoint.mjJNT_BALL)):
            a = int(start) + (3 if int(joint) == int(mj.mjtJoint.mjJNT_FREE) else 0)
            norm = np.linalg.norm(q[:, :, a:a+4], axis=-1)
            require(np.all(np.abs(norm - 1) <= 1e-4), "Non-unit quaternion in saved states")
    kind = "body" if body else "geom"
    name = body or geom
    key = mj.mj_name2id(model, mj.mjtObj.mjOBJ_BODY if body else mj.mjtObj.mjOBJ_GEOM, name)
    require(key >= 0, "Unknown body or geom")
    selected = set(map(int, np.flatnonzero(model.geom_bodyid == key))) if body else {key}
    require(selected, "Body has no directly attached geoms")
    rows = []
    for i, label in enumerate(arrays["row_id"]):
        if row_id is not None and label != row_id:
            continue
        stats = measure_row(model, selected, arrays["t"], q[i], v[i], tolerance_m)
        rows.append({"row_id": str(label), **stats})
        require(sum(len(r["pairs"]) for r in rows) <= 8192, "Too many pairs. Select a single row")
    require(rows, "Unknown row ID")
    require(model_id == file_hash(model_path) and trace_id == file_hash(trace_path), "Inputs changed during analysis")
    return {"schema": "sampled-contact-depth-v1", "binding": proof, "root_xml_sha256": model_id,
            "trace_sha256": trace_id, "mujoco": mj.__version__, "scope": {kind: name},
            "samples_per_row": len(arrays["t"]), "tolerance_m": tolerance_m, "rows": rows,
            "limits": "Sampled rigid overlaps in SI units. No between-sample evidence or model asset verification."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("model", type=Path)
    p.add_argument("trace", type=Path)
    scope = p.add_mutually_exclusive_group(required=True)
    scope.add_argument("--body")
    scope.add_argument("--geom")
    p.add_argument("--row-id")
    p.add_argument("--tolerance-m", type=float, default=0.0)
    p.add_argument("--report", type=Path)
    p.add_argument("--measures", type=Path)
    a = p.parse_args()
    try:
        result = inspect(a.model, a.trace, body=a.body, geom=a.geom, tolerance_m=a.tolerance_m,
                         row_id=a.row_id, report=a.report, measures=a.measures)
        print(json.dumps(result, allow_nan=False))
    except (ValueError, OSError, BadZipFile, RuntimeError, EOFError) as error:
        p.error(str(error))


if __name__ == "__main__":
    main()
