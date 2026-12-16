"""``mjcf.conveyor`` and ``measure.clearance``: a belt for a factory cell, and the distances a cell must keep.

    python factory_cell.py conveyor <spec json>
    python factory_cell.py clearance <spec json>

``conveyor`` writes a powered roller conveyor as MJCF (``out/conveyor.xml``), the form most factory conveyors take
and the one a rigid-body engine handles without a moving-surface hack: a frame of two side rails and ``length /
pitch`` rollers, each a cylinder on a hinge driven by a velocity actuator whose control range holds it at
``speed / radius`` rad/s, so cartons ride at ``speed`` m/s from the first step with no keyframe (the file can be
included in a larger scene by ``physics.compose`` or pasted into a model). ``name`` prefixes every element so two
belts share a scene. ``out/conveyor.json`` gives the rollers, the surface speed, the top height and the belt's ends.

``clearance`` reads a model, a ``physics.run`` trace (``rows.npz``) and a ``clearance`` .json::

    {"pairs": [{"a": "<body>", "b": "<body>", "min_m": 0.05}],
     "zones": [{"name": "operator", "box": [x0, y0, z0, x1, y1, z1], "bodies": ["<body>", ...]}]}

For each pair it measures the least distance between any geom of ``a`` and any geom of ``b`` at every sample
(MuJoCo's ``mj_geomDistance``, the signed distance, negative in penetration, searched up to 1 m past ``min_m``), its
minimum and when, and the share of samples below ``min_m``; for each zone, the share of samples in which any named
body's origin lies inside the keep-out box and the first time. ``out/clearance.json`` holds the series and
``out/metrics.json`` the verdict: ``clear`` (the blocker) is true when no pair goes below its ``min_m`` and no zone is
entered.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Any, Mapping

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402

ROLLERS_MAX = 400
PAIRS_MAX = 64
ZONES_MAX = 32
SAMPLES_MAX = 20_000


def conveyor_xml(p: Mapping[str, Any]) -> tuple[str, dict[str, Any]]:
    length, width = float(p["length"]), float(p.get("width", 0.5))
    radius = float(p.get("roller_d", 0.05)) / 2
    pitch = float(p.get("pitch", max(2.2 * radius, 0.08)))
    speed, height = float(p.get("speed", 0.3)), float(p.get("height", 0.8))
    x, y, z = (list(p.get("pos", [0, 0, 0])) + [0, 0, 0])[:3]
    yaw = float(p.get("yaw", 0.0))
    name = str(p.get("name", "belt"))
    n = int(math.floor(length / pitch + 1e-9)) + 1
    if pitch < 2 * radius:
        P.fail("params.pitch is at least the roller diameter, or rollers overlap")
    if not 2 <= n <= ROLLERS_MAX:
        P.fail(f"the belt has 2 to {ROLLERS_MAX} rollers (length / pitch + 1)")
    w = speed / radius
    lo, hi = sorted((w, w + 1e-6 * max(1.0, abs(w))))
    axle = height - radius
    rail = f'<geom name="{name}_rail_l" type="box" size="{length / 2 + radius:.6g} 0.01 {radius:.6g}" ' \
           f'pos="{length / 2:.6g} {width / 2 + 0.015:.6g} {axle:.6g}" rgba="0.3 0.3 0.33 1"/>\n' \
           f'      <geom name="{name}_rail_r" type="box" size="{length / 2 + radius:.6g} 0.01 {radius:.6g}" ' \
           f'pos="{length / 2:.6g} {-width / 2 - 0.015:.6g} {axle:.6g}" rgba="0.3 0.3 0.33 1"/>'
    rollers, acts = [], []
    for i in range(n):
        rollers.append(f'      <body name="{name}_roller{i}" pos="{i * pitch:.6g} 0 {axle:.6g}">\n'
                       f'        <joint name="{name}_axle{i}" type="hinge" axis="0 1 0" damping="0.01"/>\n'
                       f'        <geom type="cylinder" size="{radius:.6g} {width / 2:.6g}" euler="90 0 0" mass="0.5" '
                       f'friction="1.2 0.01 0.001" rgba="0.62 0.62 0.66 1"/>\n      </body>')
        acts.append(f'    <velocity name="{name}_drive{i}" joint="{name}_axle{i}" kv="5" ctrllimited="true" '
                    f'ctrlrange="{lo:.9g} {hi:.9g}"/>')
    xml = (f'<mujoco model="{name}">\n  <worldbody>\n    <body name="{name}" pos="{x:.6g} {y:.6g} {z:.6g}" '
           f'euler="0 0 {yaw:.6g}">\n      {rail}\n' + "\n".join(rollers) + "\n    </body>\n  </worldbody>\n"
           "  <actuator>\n" + "\n".join(acts) + "\n  </actuator>\n</mujoco>\n")
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    end = [x + c * (n - 1) * pitch, y + s * (n - 1) * pitch, z + height]
    info = {"name": name, "rollers": n, "pitch_m": P._f(pitch), "radius_m": P._f(radius), "roller_rad_s": P._f(w),
            "surface_speed_mps": P._f(speed), "top_m": P._f(z + height), "start": [P._f(x), P._f(y), P._f(z + height)],
            "end": [P._f(v) for v in end], "direction": [P._f(c), P._f(s), 0.0]}
    return xml, info


def conveyor(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    xml, info = conveyor_xml(spec["params"])
    P.OUT.mkdir(exist_ok=True)
    (P.OUT / "conveyor.xml").write_text(xml)
    (P.OUT / "conveyor.json").write_text(json.dumps(info, sort_keys=True, indent=1))
    report = {"op": "mjcf.conveyor", "rollers": info["rollers"], "xml_sha256": hashlib.sha256(xml.encode()).hexdigest(),
              "s_call": round(time.perf_counter() - started, 4)}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1))
    return report


def in_box(points: np.ndarray, box: list[float]) -> np.ndarray:
    """Which of [..., 3] points lie inside an axis-aligned box [x0, y0, z0, x1, y1, z1]."""
    lo, hi = np.minimum(box[:3], box[3:]), np.maximum(box[:3], box[3:])
    return np.all((points >= lo) & (points <= hi), axis=-1)


def clearance(spec: Mapping[str, Any], mujoco: Any = None) -> dict[str, Any]:
    started = time.perf_counter()
    params = spec["params"]
    if mujoco is None:
        import mujoco  # noqa: PLC0415 - the image's MuJoCo
    try:
        m = mujoco.MjModel.from_xml_path(params["model"])
    except Exception as e:  # noqa: BLE001 - MuJoCo's compile message names the fault
        P.fail(f"model does not compile: {str(e)[:300]}")
    try:
        doc = json.loads(Path(params["clearance"]).read_text())
    except (OSError, ValueError) as e:
        P.fail(f"clearance is not JSON: {str(e)[:200]}")
    pairs, zones = doc.get("pairs", []), doc.get("zones", [])
    if not isinstance(pairs, list) or not isinstance(zones, list) or not (pairs or zones):
        P.fail("clearance lists pairs, zones or both")
    if len(pairs) > PAIRS_MAX or len(zones) > ZONES_MAX:
        P.fail(f"clearance lists at most {PAIRS_MAX} pairs and {ZONES_MAX} zones")
    trace = P.read_trace(Path(params["trace"]))
    row = int(params.get("row", 0))
    if not 0 <= row < len(trace["row_id"]):
        P.fail(f"params.row is a row index below {len(trace['row_id'])}")
    qpos, t = trace["qpos"][row], np.asarray(trace["t"], dtype=np.float64)
    if qpos.shape[-1] != m.nq:
        P.fail(f"the trace has {qpos.shape[-1]} positions where the model has {m.nq}: name the model it ran in")
    if len(t) > SAMPLES_MAX:
        P.fail(f"the trace has at most {SAMPLES_MAX:,} samples")

    def body(nm: str) -> int:
        i = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, nm)
        if i < 0:
            P.fail(f"no body named {nm!r} in the model")
        return i

    geoms = lambda b: [g for g in range(m.ngeom) if m.geom_bodyid[g] == b]  # noqa: E731
    pair_ix = []
    for k, pr in enumerate(pairs):
        if not isinstance(pr, dict) or "a" not in pr or "b" not in pr:
            P.fail(f"pairs[{k}] is {{a, b, min_m}}")
        ga, gb = geoms(body(pr["a"])), geoms(body(pr["b"]))
        if not ga or not gb:
            P.fail(f"pairs[{k}]: both bodies need a geom")
        pair_ix.append((ga, gb, float(pr.get("min_m", 0.0))))
    zone_ix = []
    for k, zn in enumerate(zones):
        box = zn.get("box") if isinstance(zn, dict) else None
        if not isinstance(box, list) or len(box) != 6:
            P.fail(f"zones[{k}].box is [x0, y0, z0, x1, y1, z1]")
        zone_ix.append(([body(b) for b in zn.get("bodies", [])], [float(v) for v in box]))
    d = mujoco.MjData(m)
    dist = np.zeros((len(t), len(pair_ix)))
    inside = np.zeros((len(t), len(zone_ix)), dtype=bool)
    fromto = np.zeros(6)
    for s in range(len(t)):
        d.qpos[:] = qpos[s]
        mujoco.mj_kinematics(m, d)
        for k, (ga, gb, need) in enumerate(pair_ix):
            dist[s, k] = min(mujoco.mj_geomDistance(m, d, a, b, need + 1.0, fromto) for a in ga for b in gb)
        for k, (bodies, box) in enumerate(zone_ix):
            inside[s, k] = bool(bodies) and bool(in_box(d.xpos[bodies], box).any())
    pair_out, zone_out, clear = {}, {}, True
    for k, (pr, (_, _, need)) in enumerate(zip(pairs, pair_ix)):
        low = dist[:, k] < need
        clear &= not low.any()
        i = int(np.argmin(dist[:, k]))
        pair_out[f"{pr['a']}~{pr['b']}"] = {"min_m": P._f(dist[i, k]), "at_s": P._f(t[i]), "required_m": P._f(need),
                                           "below_share": P._f(low.mean())}
    for k, zn in enumerate(zones):
        hit = inside[:, k]
        clear &= not hit.any()
        zone_out[str(zn.get("name", f"zone{k}"))] = {"entered_share": P._f(hit.mean()),
                                                    "first_s": P._f(t[int(np.argmax(hit))]) if hit.any() else None}
    P.OUT.mkdir(exist_ok=True)
    (P.OUT / "clearance.json").write_text(json.dumps({"t": [P._f(x) for x in t], "pairs": {
        name: [P._f(x) for x in dist[:, k]] for k, name in enumerate(pair_out)}}, indent=1))
    metrics = {"clear": bool(clear), "pairs": pair_out, "zones": zone_out, "samples": len(t)}
    (P.OUT / "metrics.json").write_text(json.dumps(metrics, sort_keys=True, indent=1))
    report = {"op": "measure.clearance", "engine": f"mujoco {getattr(mujoco, '__version__', '?')} mj_geomDistance",
              "clear": metrics["clear"], "s_call": round(time.perf_counter() - started, 4)}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1))
    return report


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] not in ("conveyor", "clearance"):
        print("usage: factory_cell.py conveyor|clearance <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: (conveyor if argv[0] == "conveyor" else clearance)(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
