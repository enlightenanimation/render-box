"""``physics.keys``: a physics run's motion as an animated glTF scene that Blender (and three.js) open with every body
keyed, so an explainer film shows the measured motion and not a re-animation. The model's every body becomes a node
whose translation and rotation are keyed at each sampled state of one row of a physics.run or physics.batch
``rows.npz`` (MuJoCo's own kinematics, replayed); each geom (box, sphere, capsule, cylinder, ellipsoid, plane, height
field) is a child mesh at its place on the body, so terrain and tracks are drawn as the engine saw them. With
``contacts`` true each touching geom pair gets a glyph, a sphere at the contact point whose size follows the normal
force and which shows only while they touch, keyed by step. The scene is z-up under one root node turned to glTF's
y-up, so Blender's importer stands it the right way. keys.json gives the body names, times and the glyphs' forces."""
from __future__ import annotations

import base64
import json
import math
import struct
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
SAMPLES_MAX, GLYPHS_MAX = 20_000, 64
#: MuJoCo geom type numbers (mjtGeom).
PLANE, HFIELD, SPHERE, CAPSULE, ELLIPSOID, CYLINDER, BOX, MESH = 0, 1, 2, 3, 4, 5, 6, 7


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The run gave no result worth using."""


def _box(hx: float, hy: float, hz: float):
    corners = [(sx * hx, sy * hy, sz * hz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    quads = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return corners, [t for a, b, c, d in quads for t in ((a, b, c), (a, c, d))]


def _ellipsoid(rx: float, ry: float, rz: float, rings: int = 8, segments: int = 12):
    verts = [(0.0, 0.0, -rz)]
    for i in range(1, rings):
        phi = -math.pi / 2 + math.pi * i / rings
        verts += [(rx * math.cos(phi) * math.cos(2 * math.pi * j / segments), ry * math.cos(phi) * math.sin(2 * math.pi * j / segments),
                   rz * math.sin(phi)) for j in range(segments)]
    verts.append((0.0, 0.0, rz))
    tris = [(0, 1 + (j + 1) % segments, 1 + j) for j in range(segments)]
    for i in range(rings - 2):
        a, b = 1 + i * segments, 1 + (i + 1) * segments
        for j in range(segments):
            k = (j + 1) % segments
            tris += [(a + j, a + k, b + k), (a + j, b + k, b + j)]
    top, last = len(verts) - 1, 1 + (rings - 2) * segments
    tris += [(last + j, last + (j + 1) % segments, top) for j in range(segments)]
    return verts, tris


def _cylinder(r: float, h: float, segments: int = 16):
    verts = [(r * math.cos(2 * math.pi * j / segments), r * math.sin(2 * math.pi * j / segments), z)
             for z in (-h, h) for j in range(segments)] + [(0.0, 0.0, -h), (0.0, 0.0, h)]
    tris = []
    for j in range(segments):
        k = (j + 1) % segments
        tris += [(j, k, segments + k), (j, segments + k, segments + j),
                 (2 * segments, k, j), (2 * segments + 1, segments + j, segments + k)]
    return verts, tris


def _grid(hx: float, hy: float, top: float, heights: list[float], nrow: int, ncol: int):
    verts = [(-hx + 2 * hx * c / max(ncol - 1, 1), -hy + 2 * hy * r / max(nrow - 1, 1), top * heights[r * ncol + c])
             for r in range(nrow) for c in range(ncol)]
    tris = []
    for r in range(nrow - 1):
        for c in range(ncol - 1):
            a = r * ncol + c
            tris += [(a, a + 1, a + ncol + 1), (a, a + ncol + 1, a + ncol)]
    return verts, tris


def shape(geom: Mapping[str, Any]):
    """Vertices and triangles for one geom description: ``type`` (mjtGeom), ``size`` (MuJoCo's), and for a height
    field ``hfield`` {nrow, ncol, size, data}."""
    kind, s = int(geom["type"]), [float(v) for v in geom["size"]]
    if kind == BOX:
        return _box(*s[:3])
    if kind == SPHERE:
        return _ellipsoid(s[0], s[0], s[0])
    if kind == ELLIPSOID:
        return _ellipsoid(*s[:3])
    if kind == CYLINDER:
        return _cylinder(s[0], s[1])
    if kind == CAPSULE:      # drawn as a cylinder with the caps' length added
        return _cylinder(s[0], s[1] + s[0])
    if kind == PLANE:
        hx, hy = (s[0] or 10.0), (s[1] or 10.0)
        return [(-hx, -hy, 0.0), (hx, -hy, 0.0), (hx, hy, 0.0), (-hx, hy, 0.0)], [(0, 1, 2), (0, 2, 3)]
    if kind == HFIELD and geom.get("hfield"):
        f = geom["hfield"]
        return _grid(f["size"][0], f["size"][1], f["size"][2], f["data"], f["nrow"], f["ncol"])
    return None


class _Buffer:
    def __init__(self) -> None:
        self.data, self.views, self.accessors = bytearray(), [], []

    def add(self, values: list, kind: str, component: str = "f", target: int | None = None) -> int:
        width = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[kind]
        flat = [x for v in values for x in (v if width > 1 else (v,))]
        while len(self.data) % 4:
            self.data.append(0)
        start = len(self.data)
        self.data += struct.pack(f"<{len(flat)}{component}", *flat)
        view = {"buffer": 0, "byteOffset": start, "byteLength": len(self.data) - start}
        if target:
            view["target"] = target
        self.views.append(view)
        accessor = {"bufferView": len(self.views) - 1, "componentType": 5126 if component == "f" else 5125,
                    "count": len(values), "type": kind}
        if kind == "VEC3" and component == "f":
            accessor["min"] = [min(v[i] for v in values) for i in range(3)]
            accessor["max"] = [max(v[i] for v in values) for i in range(3)]
        if kind == "SCALAR" and component == "f":
            accessor["min"], accessor["max"] = [min(values)], [max(values)]
        self.accessors.append(accessor)
        return len(self.accessors) - 1


def _xyzw(q) -> list[float]:
    """MuJoCo's (w, x, y, z) as glTF's (x, y, z, w)."""
    return [float(q[1]), float(q[2]), float(q[3]), float(q[0])]


def gltf(bodies: list[dict[str, Any]], times: list[float], poses: list[list[tuple]], glyphs: list[dict[str, Any]]) -> dict:
    """The glTF document: ``bodies`` [{name, geoms: [{type, size, pos, quat, hfield?}]}], ``poses`` per body a list
    of (pos, quat wxyz) per time, ``glyphs`` [{name, keys: [(t, pos, force or 0)]}]."""
    buf = _Buffer()
    meshes, nodes, channels, samplers = [], [{"name": "z_up", "rotation": [-math.sqrt(0.5), 0.0, 0.0, math.sqrt(0.5)],
                                             "children": []}], [], []
    mesh_cache: dict[str, int] = {}

    def mesh_for(geom) -> int | None:
        key = json.dumps([geom["type"], geom["size"], bool(geom.get("hfield"))])
        if key not in mesh_cache:
            made = shape(geom)
            if made is None:
                return None
            verts, tris = made
            pos = buf.add([tuple(v) for v in verts], "VEC3", target=34962)
            idx = buf.add([i for t in tris for i in t], "SCALAR", "I", target=34963)
            meshes.append({"primitives": [{"attributes": {"POSITION": pos}, "indices": idx}]})
            mesh_cache[key] = len(meshes) - 1
        return mesh_cache[key]

    t_acc = buf.add([float(t) for t in times], "SCALAR")
    for body, track in zip(bodies, poses):
        index = len(nodes)
        nodes.append({"name": body["name"], "children": []})
        nodes[0]["children"].append(index)
        for k, geom in enumerate(body["geoms"]):
            m = mesh_for(geom)
            if m is None:
                continue
            nodes.append({"name": f"{body['name']}_geom{k}", "mesh": m, "translation": [float(v) for v in geom["pos"]],
                          "rotation": _xyzw(geom["quat"])})
            nodes[index]["children"].append(len(nodes) - 1)
        for path, values, kind in (("translation", [tuple(float(v) for v in p) for p, _ in track], "VEC3"),
                                   ("rotation", [tuple(_xyzw(q)) for _, q in track], "VEC4")):
            samplers.append({"input": t_acc, "output": buf.add(values, kind), "interpolation": "LINEAR"})
            channels.append({"sampler": len(samplers) - 1, "target": {"node": index, "path": path}})
    if glyphs:
        dot = mesh_for({"type": SPHERE, "size": [1.0]})
        peak = max((f for g in glyphs for _, _, f in g["keys"]), default=0.0) or 1.0
        for g in glyphs:
            index = len(nodes)
            nodes.append({"name": g["name"], "mesh": dot, "scale": [0.0, 0.0, 0.0]})
            nodes[0]["children"].append(index)
            keys = g["keys"]
            g_t = buf.add([float(t) for t, _, _ in keys], "SCALAR")
            radius = [0.005 + 0.025 * math.sqrt(f / peak) if f > 0 else 0.0 for _, _, f in keys]
            for path, values in (("translation", [tuple(float(v) for v in p) for _, p, _ in keys]),
                                 ("scale", [(r, r, r) for r in radius])):
                samplers.append({"input": g_t, "output": buf.add(values, "VEC3"), "interpolation": "STEP"})
                channels.append({"sampler": len(samplers) - 1, "target": {"node": index, "path": path}})
    return {"asset": {"version": "2.0", "generator": "Render Box physics.keys"}, "scene": 0,
            "scenes": [{"nodes": [0]}], "nodes": nodes, "meshes": meshes,
            "animations": [{"name": "physics", "channels": channels, "samplers": samplers}] if channels else [],
            "accessors": buf.accessors, "bufferViews": buf.views,
            "buffers": [{"byteLength": len(buf.data),
                         "uri": "data:application/octet-stream;base64," + base64.b64encode(bytes(buf.data)).decode()}]}


def keys(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    unknown = set(params) - {"model", "trace", "row", "contacts", "stride"}
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    try:
        import mujoco  # noqa: PLC0415 - in the image's graphics Python only
        import numpy as np  # noqa: PLC0415
    except ImportError as error:
        raise Absent(f"MuJoCo is not in this Python: {error}") from None
    model = mujoco.MjModel.from_xml_path(str(params["model"]))
    trace = np.load(str(params["trace"]), allow_pickle=False)
    row, stride = int(params.get("row", 0)), int(params.get("stride", 1))
    qpos, t = trace["qpos"], trace["t"]
    if not 0 <= row < qpos.shape[0]:
        raise Refusal(f"params.row is 0 to {qpos.shape[0] - 1}")
    if qpos.shape[2] != model.nq:
        raise Refusal(f"the trace's states have {qpos.shape[2]} coordinates; the model has {model.nq}: a different model")
    picks = list(range(0, qpos.shape[1], max(stride, 1)))[:SAMPLES_MAX]
    times = [float(t[k]) for k in picks]
    name = lambda kind, i: mujoco.mj_id2name(model, kind, i) or f"{'body' if kind == mujoco.mjtObj.mjOBJ_BODY else 'geom'}{i}"
    bodies = []
    for b in range(1, model.nbody):
        geoms = []
        for g in range(model.ngeom):
            if int(model.geom_bodyid[g]) != b:
                continue
            geom = {"type": int(model.geom_type[g]), "size": [float(v) for v in model.geom_size[g]],
                    "pos": [float(v) for v in model.geom_pos[g]], "quat": [float(v) for v in model.geom_quat[g]]}
            if geom["type"] == HFIELD:
                h = int(model.geom_dataid[g])
                nrow, ncol, adr = int(model.hfield_nrow[h]), int(model.hfield_ncol[h]), int(model.hfield_adr[h])
                geom["hfield"] = {"nrow": nrow, "ncol": ncol, "size": [float(v) for v in model.hfield_size[h]],
                                  "data": [float(v) for v in model.hfield_data[adr:adr + nrow * ncol]]}
            geoms.append(geom)
        bodies.append({"name": name(mujoco.mjtObj.mjOBJ_BODY, b), "geoms": geoms})
    world = {"name": "world", "geoms": [g for g in ({"type": int(model.geom_type[i]), "size": [float(v) for v in model.geom_size[i]],
                                                      "pos": [float(v) for v in model.geom_pos[i]], "quat": [float(v) for v in model.geom_quat[i]]}
                                                     for i in range(model.ngeom) if int(model.geom_bodyid[i]) == 0)]}
    data = mujoco.MjData(model)
    poses: list[list[tuple]] = [[] for _ in bodies]
    touching: dict[str, list] = {}
    force = np.zeros(6)
    for step, k in enumerate(picks):
        if not np.isfinite(qpos[row, k]).all():
            raise Failure(f"sample {k} of row {row} is not finite: key a row that did not diverge")
        data.qpos[:] = qpos[row, k]
        (mujoco.mj_forward if params.get("contacts") else mujoco.mj_kinematics)(model, data)
        for i in range(len(bodies)):
            poses[i].append((data.xpos[i + 1].copy(), data.xquat[i + 1].copy()))
        if params.get("contacts"):
            now = {}
            for c in range(int(data.ncon)):
                contact = data.contact[c]
                if contact.dist > 0:
                    continue
                mujoco.mj_contactForce(model, data, c, force)
                pair = f"{name(mujoco.mjtObj.mjOBJ_GEOM, int(contact.geom[0]))}__{name(mujoco.mjtObj.mjOBJ_GEOM, int(contact.geom[1]))}"
                now[pair] = ([float(v) for v in contact.pos], abs(float(force[0])))
            for pair in set(touching) | set(now):
                if pair not in touching:
                    if len(touching) >= GLYPHS_MAX:
                        continue
                    touching[pair] = [(times[step - 1] if step else times[0], now[pair][0], 0.0)] if step else []
                pos, f = now.get(pair, (touching[pair][-1][1] if touching[pair] else [0.0, 0.0, 0.0], 0.0))
                touching[pair].append((times[step], pos, f))
    glyphs = [{"name": f"contact_{pair}", "keys": keys_} for pair, keys_ in sorted(touching.items()) if keys_]
    document = gltf([world] + bodies, times, [[((0.0, 0.0, 0.0), (1.0, 0.0, 0.0, 0.0))] * len(times)] + poses, glyphs)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "keys.gltf").write_text(json.dumps(document))
    report = {"op": "physics.keys", "row": row, "samples": len(times), "t_start": times[0], "t_end": times[-1],
              "bodies": [b["name"] for b in bodies], "glyphs": [{"pair": g["name"][8:], "peak_force_n": round(max(f for _, _, f in g["keys"]), 4)}
                                                               for g in glyphs],
              "glyphs_dropped": max(0, len(touching) - GLYPHS_MAX),
              "blender": "bpy.ops.import_scene.gltf(filepath='keys.gltf') gives one object per body, named as in the model, "
                         "with the motion as its action; frame = time x fps"}
    (OUT / "keys.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"samples": len(times), "bodies": len(bodies), "glyphs": len(glyphs)}
