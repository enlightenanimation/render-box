"""Soft food, dough and grains in 3D on the CPU, with tools that press, cut, squeeze and pour them: ``softbody.mpm``.

    python soft_solid.py scene <spec json> <kernel python>     # reads the scene, samples it, places the tools in time
    python soft_solid.py solve <folder> <spec json>            # the second half, in the interpreter that holds numba

The material point method (``mpm_kernel.py``): particles carry the material, a grid carries the motion. Materials are
neo-Hookean (jelly) and plastic with a yield stress (dough, butter, soft fruit). Sand, rice and sugar are spheres that press,
rub and roll (``grain_kernel.py``), in a scene of their own. Tools are rigid and move on a schedule or with a body of a recorded MuJoCo motion; the material does not push
them back, and the force on each tool is measured.

A knife is a thin box that ``cuts``. Material under its edge is crushed to a soft kerf, and once the edge has passed
through a piece the two sides become two pieces that press on each other and never join again.
"""
from __future__ import annotations

import json
import math
import os
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import media_sim as M  # noqa: E402
import physics as P  # noqa: E402
import sph_fluid as F  # noqa: E402
from mesh_solid import Solid, lattice_inside  # noqa: E402

SCENE = "render.soft_scene.v1"
#: density kg/m3, Young's modulus Pa, Poisson's ratio, then a yield stress Pa (plastic) or a friction angle in degrees
#: (grains: the slope a poured heap of them rests at). Typical starting values for the kitchen at room temperature, not a
#: measurement of anyone's food; the three slopes are measured heaps (arXiv 2112.05264, table 1).
MATERIALS = {
    "jelly": ("elastic", 1030.0, 1.0e4, 0.45, None), "rubber": ("elastic", 1100.0, 1.0e5, 0.45, None),
    "dough": ("plastic", 1150.0, 2.0e4, 0.4, 600.0), "butter": ("plastic", 910.0, 1.0e5, 0.4, 1.0e4),
    "fruit": ("plastic", 950.0, 1.0e5, 0.35, 1.5e4), "clay": ("plastic", 1800.0, 1.0e5, 0.4, 8.0e3),
    "sand": ("grains", 1600.0, 5.0e4, 0.3, 33.9), "rice": ("grains", 850.0, 5.0e4, 0.3, 28.0),
    "sugar": ("grains", 850.0, 5.0e4, 0.3, 31.7)}
MODELS = {"elastic": 0, "plastic": 1, "grains": 2}
SHAPES = ("box", "sphere", "cylinder", "mesh")
TOOLS = {"box": 0, "sphere": 1, "cylinder": 2, "cup": 3, "tray": 4}
PARTICLES_MAX = 1_000_000
NODES_MAX = 40_000_000
PIECES_MAX = 8
TOOLS_MAX = 16
SAMPLES_MAX = 2_000
STEPS_MAX = 2_000_000
PAD = 3
#: A tool's walls are at least this many cells thick on the grid, or material leaks through them.
THIN = 1.5
KERF_YIELD = 0.02
#: Grains (``grain_kernel.py``) are spheres of ``GRAIN`` half cells, so that a heap, whose spheres fill 0.6 of its room, takes
#: one half-cell cube a grain; their sizes spread by ``SPREAD`` either way, or they stack like cannon balls. A grain starts
#: ``PITCH`` diameters from its neighbours.
GRAIN = (6 * 0.6 / math.pi) ** (1 / 3)
SPREAD = 0.05
PITCH = 1.12
#: Sliding friction between grains, and the rolling resistance that rests a poured heap at each slope: the mean of 180 and 204 ml
#: poured from 10 cm at 136 and 68 ml a second, 2.6 mm grains (hosted, 22 Dec 2026; the slow pour rests 1 to 4 degrees steeper).
GRAIN_RUB = 0.5
SLOPES = (18.0, 25.5, 28.0, 31.5, 33.9, 35.0, 39.5)
ROLLS = (0.05, 0.10, 0.121, 0.152, 0.18, 0.20, 0.30)
#: Sliding and rolling stiffness over the normal one, and the share of critical damping: a dropped grain bounces a little.
GRAIN_SPRING = (0.4, 0.2, 0.3)


def rolling(angle_deg: float) -> float:
    """The rolling resistance (a share of the grain's radius) that makes a poured heap rest at ``angle_deg``."""
    return float(np.interp(angle_deg, SLOPES, ROLLS))


def material(doc: Mapping[str, Any], where: str) -> dict[str, float]:
    name = doc.get("material")
    if name not in MATERIALS:
        P.fail(f"{where}: material is one of {', '.join(MATERIALS)}; density, young, poisson, yield_stress and "
               "friction_deg override its values")
    kind, density, young, poisson, last = MATERIALS[name]
    density, young, poisson = (float(doc.get(k, v)) for k, v in (("density", density), ("young", young), ("poisson", poisson)))
    if not (10 <= density <= 20_000 and 100 <= young <= 1e8 and 0 <= poisson <= 0.49):
        P.fail(f"{where}: density 10 to 20,000 kg/m3, young 100 to 1e8 Pa and poisson 0 to 0.49")
    limit = 0.0
    if kind == "plastic":
        limit = float(doc.get("yield_stress", last))
        if not limit > 0:
            P.fail(f"{where}: yield_stress is a positive number of Pa")
    elif kind == "grains":
        angle = float(doc.get("friction_deg", last))
        if not SLOPES[0] <= angle <= SLOPES[-1]:
            P.fail(f"{where}: friction_deg, the slope a poured heap rests at, is {SLOPES[0]:g} to {SLOPES[-1]:g}")
        limit = rolling(angle)
    if kind == "grains" and {"young", "poisson"} & set(doc):
        P.fail(f"{where}: {name} is grains, which take density and friction_deg")
    for field, kinds in (("yield_stress", "plastic"), ("friction_deg", "grains")):
        if field in doc and kind != kinds:
            P.fail(f"{where}: {field} belongs to a material that is {kinds}, and {name} is {kind}")
    return {"model": MODELS[kind], "density": density, "mu": young / (2 * (1 + poisson)), "limit": limit,
            "lam": young * poisson / ((1 + poisson) * (1 - 2 * poisson)), "young": young}


def packed_points(lo: Sequence[float], hi: Sequence[float], step: float, inside: Any) -> np.ndarray:
    """Grains in the box from ``lo`` to ``hi`` that stay apart: layers of squares, each layer set over the gaps of the last,
    one grain to a ``step`` cube of room. ``inside`` answers for a lattice given by its three axes."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    wide = PITCH * GRAIN * step
    tall = step ** 3 / wide ** 2
    if float(np.prod(np.maximum((hi - lo) / step, 1))) > 4 * PARTICLES_MAX:
        P.fail(f"an object is past {PARTICLES_MAX:,} particles: raise params.cell")
    parts = []
    for odd in (0, 1):
        axes = []
        for k in range(2):
            n = int(max(hi[k] - lo[k], 0) / wide + 1e-9) + 1 - odd
            axes.append((lo[k] + hi[k]) / 2 + (np.arange(n) - (n - 1) / 2) * wide)
        axes.append(np.arange(lo[2] + odd * tall, hi[2] + 1e-9, 2 * tall))
        if all(len(a) for a in axes):
            parts.append(np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)[inside(axes).ravel()])
    pts = np.concatenate(parts) if parts else np.zeros((0, 3))
    return pts[np.lexsort((pts[:, 1], pts[:, 0], pts[:, 2]))]


def grid_points(lo: Sequence[float], hi: Sequence[float], step: float, mesh: tuple[np.ndarray, np.ndarray] | None = None
                ) -> np.ndarray:
    """A lattice of ``step`` cubes centred in the box from ``lo`` to ``hi``, or its part inside a closed mesh."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    n = np.maximum(np.round((hi - lo) / step), 1).astype(int)
    if float(np.prod(n.astype(float))) > 4 * PARTICLES_MAX:
        P.fail(f"an object is past {PARTICLES_MAX:,} particles: raise params.cell")
    axes = [lo[k] + (hi[k] - lo[k]) / 2 + (np.arange(n[k]) - (n[k] - 1) / 2) * step for k in range(3)]
    pts = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)
    return pts if mesh is None else pts[lattice_inside(axes, *mesh).ravel()]


def sample(doc: Mapping[str, Any], where: str, step: float, inputs: Sequence[str], grains: bool = False) -> np.ndarray:
    """One object's particles in the world; its origin is its bottom centre. Grains keep half a grain off its faces."""
    shape, off = doc.get("shape"), 0.525 * GRAIN * step if grains else 0.0

    def fill(lo: Sequence[float], hi: Sequence[float], held: Any) -> np.ndarray:
        if grains:
            return packed_points(np.asarray(lo, float) + off, np.asarray(hi, float) - off, step,
                                 lambda axes: held(np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)))
        pts = grid_points(lo, hi, step)
        return pts[held(pts)]
    if shape == "box":
        size = M.numbers(doc.get("size"), 3, f"{where} size")
        if (size <= 0).any():
            P.fail(f"{where}: size is three positive metres")
        pts = fill([-size[0] / 2, -size[1] / 2, 0], [size[0] / 2, size[1] / 2, size[2]], lambda q: np.ones(len(q), bool))
    elif shape in ("sphere", "cylinder"):
        r, h = float(doc.get("radius", 0)), float(doc.get("height", 0)) if shape == "cylinder" else 2 * float(doc.get("radius", 0))
        if not (r > 0 and h > 0):
            P.fail(f"{where}: a sphere takes radius, a cylinder radius and height, positive metres")
        pts = fill([-r, -r, 0], [r, r, h], lambda q: (np.hypot(q[:, 0], q[:, 1]) if shape == "cylinder" else
                                                      np.linalg.norm(q - [0, 0, r], axis=1)) <= r - off)
    elif shape == "mesh":
        if doc.get("mesh") not in inputs:
            P.fail(f"{where}: mesh names a .obj or .stl among the call's inputs")
        verts, faces = F.read_mesh(doc["mesh"])
        if grains:
            solid = Solid(verts, faces, where)
            pts = fill(verts.min(0), verts.max(0), lambda q: solid.at(q)[0] <= -min(off, 2 * solid.h))
        else:
            pts = grid_points(verts.min(0), verts.max(0), step, (verts, faces))
    else:
        P.fail(f"{where}: shape is one of {', '.join(SHAPES)}")
    if len(pts) < 64:
        P.fail(f"{where} is {len(pts)} particles: lower params.cell until it is several cells across")
    quat = F.turn(doc, where)
    return pts @ F.matrix(quat).T + M.numbers(doc.get("pos", [0, 0, 0]), 3, f"{where} pos")


def stream(doc: Mapping[str, Any], where: str, step: float, seconds: float, grains: bool = False) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """A falling stream: its particles, when each enters, and its speed."""
    pos = M.numbers(doc.get("pos"), 3, f"{where} pos")
    r, speed = float(doc.get("radius", 0)), float(doc.get("speed", 0))
    start, stop = float(doc.get("start", 0)), min(float(doc.get("stop", seconds)), seconds)
    if not (r > 0 and 0 < speed <= 20 and 0 <= start < stop):
        P.fail(f"{where}: a stream takes pos, radius (m), speed (m/s down, at most 20), start and stop (s)")
    tall = step
    if grains:
        tall = step / (PITCH * GRAIN) ** 2
        layers = packed_points([-r, -r, 0], [r, r, 1.5 * tall], step, lambda axes: np.hypot(*np.meshgrid(*axes, indexing="ij")[:2]) <= r)
        discs = [layers[layers[:, 2] < tall / 2], layers[layers[:, 2] > tall / 2]]
    else:
        disc = grid_points([-r, -r, 0], [r, r, step], step)
        discs = [disc[np.hypot(disc[:, 0], disc[:, 1]) <= r]] * 2
    for disc in discs:
        disc[:, 2] = 0
    layers = int((stop - start) * speed / tall)
    if min(map(len, discs)) < 4 or layers < 1:
        P.fail(f"{where}: under 4 particles across or no layer in its time: lower params.cell or widen it")
    many = [len(discs[k % 2]) for k in range(layers)]
    if sum(many) > PARTICLES_MAX:
        P.fail(f"{where} is past {PARTICLES_MAX:,} particles: raise params.cell")
    pts = np.concatenate([discs[k % 2] for k in range(layers)]) + pos
    return pts, np.repeat(start + np.arange(layers) * tall / speed, many), np.array([0, 0, -speed])


class Tool:
    """A rigid shape the material meets; its motion is ``sph_fluid.Body``'s."""

    def __init__(self, doc: Mapping[str, Any], index: int, cell: float) -> None:
        self.name = str(doc.get("name") or f"tool{index}")
        where = f"scene tools[{index}] ({self.name})"
        self.shape = doc.get("shape")
        known = {"name", "shape", "size", "radius", "height", "wall", "pos", "euler_deg", "quat", "path", "pivot", "body",
                 "friction", "cuts"}
        if self.shape not in TOOLS:
            P.fail(f"{where}: shape is one of {', '.join(TOOLS)}")
        if set(doc) - known:
            P.fail(f"{where}: unknown field {', '.join(sorted(set(doc) - known))}; it takes {', '.join(sorted(known))}")
        self.friction, self.cuts = float(doc.get("friction", 0.3)), bool(doc.get("cuts", False))
        thin, moves = THIN * cell, {k: doc[k] for k in ("name", "pos", "euler_deg", "quat", "path", "pivot", "body") if k in doc}
        size = [float(v) for v in doc.get("size") or []]
        r, h, wall = float(doc.get("radius", 0)), float(doc.get("height", 0)), float(doc.get("wall", 0.004))
        if (self.shape in ("box", "tray") and (len(size) != 3 or min(size) <= 0)) or (
                self.shape in ("sphere", "cylinder", "cup") and r <= 0) or (self.shape in ("cylinder", "cup") and h <= 0):
            P.fail(f"{where}: a box or tray takes size [x, y, z], a sphere radius, a cylinder or cup radius and height, "
                   "positive metres")
        if self.cuts and self.shape != "box":
            P.fail(f"{where}: a tool that cuts is a box: size [thickness, length, height], its edge at the bottom")
        if self.shape == "box":
            dims = [max(v, thin) for v in size] + [0]
            mesh = F.box_mesh([-dims[0] / 2, -dims[1] / 2, 0], [dims[0] / 2, dims[1] / 2, dims[2]])
        elif self.shape == "tray":  # size is the inner room; a thin wall grows outwards, its floor too
            wall = max(wall, thin)
            dims = [size[0] + 2 * wall, size[1] + 2 * wall, size[2] + wall, wall]
            mesh = F.tray_mesh(size, wall)
        elif self.shape == "cup":
            wall = max(wall, thin)
            dims = [r + wall, 0, h + wall, wall]
            mesh = F.revolve([(0, 0), (r + wall, 0), (r + wall, h + wall), (r, h + wall), (r, wall), (0, wall)])
        elif self.shape == "cylinder":
            dims = [r, 0, max(h, thin), 0]
            mesh = F.revolve([(0, 0), (r, 0), (r, dims[2]), (0, dims[2])])
        else:
            dims = [r, 0, 0, 0]
            mesh = F.revolve([(r * math.sin(a), r - r * math.cos(a)) for a in np.linspace(0, math.pi, 25)])
        self.dims, self.verts, self.faces = np.asarray(dims, float), *mesh
        self.motion = F.Body({"shape": "cup", **moves}, index, [])
        self.motion.name = self.name


def scene_stage(spec: Mapping[str, Any]) -> dict[str, Any]:
    """Everything the solver needs, as arrays."""
    params = spec["params"]
    scene = M.read_json(params.get("scene"), SCENE, "scene")
    if set(scene) - {"schema", "domain", "objects", "tools"}:
        P.fail(f"scene holds domain, objects and tools, not {', '.join(sorted(set(scene) - {'schema', 'domain', 'objects', 'tools'}))}")
    seconds, fps, cell = float(params["seconds"]), float(params.get("fps", 30)), float(params.get("cell", 0.005))
    if round(seconds * fps) < 1 or seconds * fps > SAMPLES_MAX:
        P.fail(f"params.seconds times params.fps is 1 to {SAMPLES_MAX:,} samples")
    domain = M.numbers(scene.get("domain"), 6, "scene domain [x0, y0, z0, x1, y1, z1]")
    if (domain[3:] - domain[:3] < 6 * cell).any():
        P.fail("scene domain is [x0, y0, z0, x1, y1, z1], at least 6 cells a side")
    docs, tools = scene.get("objects") or [], [Tool(d, i, cell) for i, d in enumerate(scene.get("tools") or [])]
    if not 1 <= len(docs) <= PIECES_MAX or len(tools) > TOOLS_MAX:
        P.fail(f"scene objects is 1 to {PIECES_MAX} and tools at most {TOOLS_MAX}")
    names = [str(d.get("name") or f"object{i}") for i, d in enumerate(docs)]
    if len(set(names)) != len(names) or len({t.name for t in tools}) != len(tools):
        P.fail("scene objects have a name each, no two the same, and so do its tools")
    F.follow_trace([t.motion for t in tools], params)
    step = cell / 2
    parts, late, speeds, stuffs = [], [], [], []
    kinds = {MATERIALS[doc["material"]][0] for doc in docs if doc.get("material") in MATERIALS}
    grains = kinds == {"grains"}
    if "grains" in kinds and not grains:
        P.fail("scene objects are all grains (sand, rice, sugar) or none of them: run the grains in a scene of their own")
    for i, doc in enumerate(docs):
        where = f"scene objects[{i}] ({names[i]})"
        known = {"name", "shape", "size", "radius", "height", "mesh", "pos", "euler_deg", "quat", "velocity", "material", "density",
                 "young", "poisson", "yield_stress", "friction_deg", "speed", "start", "stop"}
        if set(doc) - known:
            P.fail(f"{where}: unknown field {', '.join(sorted(set(doc) - known))}; it takes {', '.join(sorted(known))}")
        stuffs.append(material(doc, where))
        if doc.get("shape") == "stream":
            pts, when, speed = stream(doc, where, step, seconds, grains)
        else:
            pts = sample(doc, where, step, spec.get("inputs") or [], grains)
            when, speed = np.zeros(len(pts)), M.numbers(doc.get("velocity", [0, 0, 0]), 3, f"{where} velocity")
        if ((pts < domain[:3] - 1e-9) | (pts > domain[3:] + 1e-9)).any():
            P.fail(f"{where} starts outside the domain")
        parts.append(pts)
        late.append(when)
        speeds.append(np.tile(speed, (len(pts), 1)))
    pts, when = np.concatenate(parts), np.concatenate(late)
    if len(pts) > PARTICLES_MAX:
        P.fail(f"{len(pts):,} particles are past {PARTICLES_MAX:,}: raise params.cell")
    label = np.repeat(np.arange(len(docs)), [len(p) for p in parts])
    order = np.argsort(when, kind="stable")
    gravity = float(np.linalg.norm(M.numbers(params.get("gravity", [0, 0, -9.81]), 3, "params.gravity")))
    sound = max(math.sqrt((m["lam"] + 2 * m["mu"]) / m["density"]) for m in stuffs)
    heavy = max(m["density"] for m in stuffs) * step ** 3
    fast = math.sqrt(max(float((np.concatenate(speeds) ** 2).sum(axis=1).max()), 1e-4) + 2 * gravity * (domain[5] - domain[2]))
    every = seconds / math.ceil(seconds / 5e-4)
    looks = np.arange(math.ceil(seconds / every) + 2) * every
    if grains:  # a grain that drops the height of the domain, or a tool at full speed, presses 8 % into the next one
        for t in tools:
            if t.motion.moving:
                ends = np.array([p + t.verts[::max(len(t.verts) // 64, 1)] @ F.matrix(q).T for p, q in map(t.motion.pose, looks)])
                fast = max(fast, float(np.linalg.norm(np.diff(ends, axis=0), axis=2).max()) / every)
    stiff = heavy * (fast / (0.08 * GRAIN * step)) ** 2 / 2
    dt = float(params.get("dt", 0.15 * math.sqrt(heavy / stiff) if grains else 0.25 * cell / (sound + 2.0)))
    steps = math.ceil(seconds / dt)
    if steps > STEPS_MAX:
        P.fail(f"{steps:,} steps are past {STEPS_MAX:,}: shorten params.seconds, raise params.cell or use a softer young" if not grains else
               f"{steps:,} steps are past {STEPS_MAX:,}: shorten params.seconds, raise params.cell or lower the domain")
    shape = np.ceil((domain[3:] - domain[:3]) / cell - 1e-6).astype(int) + 2 * PAD + 1
    room = min(PIECES_MAX, len(docs) + sum(t.cuts for t in tools) * len(docs))
    if float(np.prod(shape.astype(float))) * room > NODES_MAX:
        P.fail(f"a grid of {' x '.join(map(str, shape))} nodes for {room} pieces is past {NODES_MAX:,}: raise params.cell or "
               "shrink the domain")
    times = looks if grains else np.arange(steps + 2) * dt
    poses = [[t.motion.pose(float(s)) for s in times] if t.motion.moving else [t.motion.pose(0.0)] for t in tools]
    folder = Path(tempfile.mkdtemp(prefix="mpm"))
    arrays = {"points": pts[order], "when": when[order], "label": label[order], "speed": np.concatenate(speeds)[order],
              "domain": domain, "shape": shape, "dt": dt, "steps": steps, "room": room, "grains": grains, "stiff": stiff, "every": every, "names": np.asarray(names, dtype=str),
              "tool_names": np.asarray([t.name for t in tools], dtype=str), "tool_kind": np.array([TOOLS[t.shape] for t in tools], int),
              "tool_dims": np.array([t.dims for t in tools]).reshape(-1, 4), "tool_friction": np.array([t.friction for t in tools], float),
              "tool_cuts": np.array([t.cuts for t in tools], bool)}
    for key in ("model", "density", "mu", "lam", "limit", "young"):
        arrays[f"stuff_{key}"] = np.array([m[key] for m in stuffs], float)
    for i, moves in enumerate(poses):
        arrays[f"tool_pos_{i}"], arrays[f"tool_quat_{i}"] = np.array([p for p, _ in moves]), np.array([q for _, q in moves])
    np.savez(folder / "scene.npz", **arrays)
    if tools:
        (P.OUT / "tools").mkdir(parents=True, exist_ok=True)
    for t in tools:
        F.write_obj(P.OUT / "tools" / f"{t.name}.obj", t.verts, t.faces)
    return {"folder": str(folder)}


# -- the solve ---------------------------------------------------------------------------------------------------

def spans(points: np.ndarray, step: float) -> dict[str, float]:
    """A piece's height and widths, its half-spacing included; stray grains (the last 0.5 % each side) left out."""
    lo, hi = np.percentile(points, [0.25, 99.75], axis=0)
    return {"height": float(hi[2] - lo[2]) + step, "width_x": float(hi[0] - lo[0]) + step, "width_y": float(hi[1] - lo[1]) + step}


def repose(points: np.ndarray, floor: float, step: float) -> float | None:
    """The slope of a heap on the floor in degrees: the height of its surface against distance from its axis, fitted
    between a fifth and four fifths of its height."""
    axis = np.median(points[:, :2], axis=0)
    r, z = np.linalg.norm(points[:, :2] - axis, axis=1), points[:, 2] - floor
    ring = (r / (2 * step)).astype(int)
    rows = [((k + 0.5) * 2 * step, float(np.percentile(z[ring == k], 99))) for k in range(ring.max() + 1) if (ring == k).sum() >= 8]
    if len(rows) < 6:
        return None
    r, z = np.array(rows).T
    mid = (z > 0.2 * z.max()) & (z < 0.8 * z.max())
    if mid.sum() < 4:
        return None
    return math.degrees(math.atan(-np.polyfit(r[mid], z[mid], 1)[0]))


def solve_stage(folder: str, spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    import numba  # noqa: PLC0415 - the kernel's interpreter holds it
    import mpm_kernel as K  # noqa: PLC0415
    numba.set_num_threads(min(numba.config.NUMBA_NUM_THREADS, F.cores(), F.THREADS_MAX))
    params = spec["params"]
    with np.load(Path(folder) / "scene.npz") as z:
        d = {k: z[k] for k in z.files}
    if d["grains"]:
        return solve_grains(spec, d, started)
    f, cell, dt, steps = np.float32, float(params.get("cell", 0.005)), float(d["dt"]), int(d["steps"])
    fps, seconds = float(params.get("fps", 30)), float(params["seconds"])
    gravity = M.numbers(params.get("gravity", [0, 0, -9.81]), 3, "params.gravity")
    step, corner = cell / 2, d["domain"][:3] - PAD * cell
    label0 = d["label"].astype(np.int64)
    label, total = label0.copy(), len(label0)
    pick = lambda key: d[f"stuff_{key}"][label0]  # noqa: E731
    vol0 = step ** 3
    x, v = (d["points"] - corner).astype(f), d["speed"].astype(f)
    C, G = np.zeros((total, 3, 3), f), np.tile(np.eye(3, dtype=f), (total, 1, 1))
    S = np.zeros((total, 6), f)
    model, mu, lam, limit = pick("model").astype(np.int64), pick("mu"), pick("lam"), pick("limit")
    vol, mass = np.full(total, vol0, f), (pick("density") * vol0).astype(f)
    labels, room, origin = len(d["names"]), int(d["room"]), list(range(len(d["names"])))
    grid = np.zeros((room, *d["shape"], 4), f)
    full = np.array([d["stuff_density"][k] * cell ** 3 for k in origin] + [1.0] * (room - labels))
    blocks = ((d["shape"][0] + 3) // 4) * ((d["shape"][1] + 3) // 4)
    order, start = np.zeros(total, np.int64), np.zeros(blocks + 1, np.int64)
    n_tools = len(d["tool_names"])
    tp = [d[f"tool_pos_{i}"] - corner for i in range(n_tools)]
    tq = [d[f"tool_quat_{i}"] for i in range(n_tools)]
    still = [len(p) == 1 for p in tp]
    R, pos = np.zeros((n_tools, 3, 3)), np.zeros((n_tools, 3))
    vel, spin = np.zeros((n_tools, 3)), np.zeros((n_tools, 3))
    push, gained = np.zeros((n_tools, blocks, 3)), np.zeros((n_tools, 3))
    cutters = [i for i in range(n_tools) if d["tool_cuts"][i]]
    passed: set[tuple[int, int]] = set()
    count = int(round(seconds * fps))
    frames = np.full((count + 1, total, 3), np.nan, f)
    pieces_at = np.full((count + 1, total), -1, np.int8)
    forces, spots, turns = np.zeros((count + 1, n_tools, 3)), np.zeros((count + 1, n_tools, 3)), np.zeros((count + 1, n_tools, 4))
    cuts: list[dict[str, Any]] = []
    near = max(1, int(0.25 * cell / (dt * 2.0)))  # a tool at 2 m/s moves a quarter of a cell between two looks

    def place(k: int) -> None:
        for i in range(n_tools):
            if still[i] and k:
                continue
            a, b = (0, 0) if still[i] else (min(k, len(tp[i]) - 2), min(k, len(tp[i]) - 2) + 1)
            pos[i], R[i] = tp[i][a], F.matrix(tq[i][a])
            if not still[i]:
                vel[i] = (tp[i][b] - tp[i][a]) / dt
                q = F.multiply(tq[i][b], tq[i][a] * np.array([1, -1, -1, -1]))
                spin[i] = 2 * (q[1:] if q[0] >= 0 else -q[1:]) / dt

    def keep(k: int, active: int) -> None:
        frames[k, :active], pieces_at[k, :active] = x[:active] + corner.astype(f), label[:active]
        for i in range(n_tools):
            spots[k, i], turns[k, i] = pos[i] + corner, tq[i][0 if still[i] else min(int(round(k / fps / dt)), len(tq[i]) - 1)]

    def cut(active: int, now: float) -> None:
        nonlocal labels
        for i in cutters:
            local = (x[:active] - pos[i]) @ R[i]
            thick, length = d["tool_dims"][i][0], d["tool_dims"][i][1]
            kerf = (np.abs(local[:, 0]) < thick / 2 + 0.5 * cell) & (np.abs(local[:, 1]) < length / 2) & (local[:, 2] > -1.5 * cell)
            soft = kerf & (local[:, 2] < d["tool_dims"][i][2])
            at = np.flatnonzero(soft)
            weak = KERF_YIELD * d["stuff_young"][label0[at]]
            limit[at] = np.where(model[at] == 0, weak, np.minimum(limit[at], weak))
            model[at] = 1
            for lab in range(labels):
                mine = np.flatnonzero(label[:active] == lab)
                here = local[mine]
                slab = np.abs(here[:, 0]) < thick / 2 + cell
                if not len(mine) or not slab.any() or here[slab, 2].min() > 0.5 * cell:
                    passed.discard((i, lab))
                    continue
                plus = here[:, 0] > 0
                through = here[slab, 2].min() > -1.1 * cell and (np.abs(here[slab, 1]) < length / 2).all()
                if (i, lab) in passed or not through or not 0.01 < plus.mean() < 0.99:
                    continue
                if labels == room:
                    P.fail(f"more than {room} pieces: start fewer objects or cuts, at most {PIECES_MAX} pieces in all")
                label[mine[plus]] = labels
                full[labels] = full[lab]
                origin.append(origin[lab])
                passed.update({(i, lab), (i, labels)})
                cuts.append({"t": round(now, 4), "tool": str(d["tool_names"][i]), "object": str(d["names"][origin[lab]])})
                labels += 1

    place(0)
    active = int(np.searchsorted(d["when"], 0.0, "right"))
    keep(0, active)
    taken, since, compile_s = 1, 0, 0.0
    solving = time.perf_counter()
    for k in range(steps):
        now = k * dt
        active = int(np.searchsorted(d["when"], now + 1e-12, "right"))
        place(k)
        if cutters and k % near == 0:
            cut(active, now)
        if active:
            K.step(x, v, C, G, S, label, model, mu, lam, limit, vol, mass, active, labels, full, grid, cell, dt,
                   gravity, order, start, float(params.get("floor_friction", 0.5)), float(params.get("piece_friction", 0.3)),
                   d["tool_kind"], d["tool_dims"], pos, R, vel, spin, d["tool_friction"], push)
            gained += push.sum(axis=1)
        if k == 0:
            compile_s = time.perf_counter() - solving
        since += 1
        if taken <= count and now + dt >= taken / fps - 1e-9:
            fastest = float(np.sqrt((v[:active].astype(float) ** 2).sum(axis=1).max(initial=0)))
            if not math.isfinite(fastest) or fastest * dt > 0.5 * cell:
                P.fail(f"the material blew apart by {now:.4f} s ({fastest:.0f} m/s): slow the tools, keep them off the "
                       "material at the start, or lower params.dt", "UNSTABLE")
            forces[taken] = gained / (since * dt)
            gained[:], since = 0, 0
            place(min(k + 1, steps))
            keep(taken, active)
            taken += 1
    solve_s = time.perf_counter() - solving
    if taken <= count:
        keep(count, active)
    return report(spec, d, frames, pieces_at, forces, spots, turns, G, cuts, origin,
                  {"cell_m": cell, "dt_s": dt, "steps": steps, "threads": int(numba.get_num_threads()), "compile_s": round(compile_s, 2),
                   "solve_s": round(solve_s, 2), "particle_steps_per_s": round(active * steps / max(solve_s - compile_s, 1e-9))}, v[:active], started)


def solve_grains(spec: Mapping[str, Any], d: Mapping[str, np.ndarray], started: float) -> dict[str, Any]:
    import grain_kernel as K  # noqa: PLC0415 - the kernel's interpreter holds numba
    import numba  # noqa: PLC0415
    params = spec["params"]
    cell, dt, steps, every = float(params.get("cell", 0.005)), float(d["dt"]), int(d["steps"]), float(d["every"])
    fps, step = float(params.get("fps", 30)), cell / 2
    label, total, n_tools = d["label"].astype(np.int64), len(d["label"]), len(d["tool_names"])
    rng = np.random.default_rng(int(params.get("seed", 0)))
    r = GRAIN * step / 2 * (1 + SPREAD * (2 * rng.random(total) - 1))
    x, v, w = d["points"] + 0.01 * GRAIN * step * (2 * rng.random((total, 3)) - 1), d["speed"].astype(float), np.zeros((total, 3))
    cube = r ** 3 / np.mean(r ** 3)
    m = d["stuff_density"][label] * step ** 3 * cube
    mu, roll = np.full(total, GRAIN_RUB), d["stuff_limit"][label]
    k = np.array([float(d["stiff"]), GRAIN_SPRING[0] * float(d["stiff"]), GRAIN_SPRING[1] * float(d["stiff"]), GRAIN_SPRING[2]])
    near, count = np.zeros((total, K.MOST), np.int32), np.zeros(total, np.int64)
    hist, wall = np.zeros((total, K.MOST, 6)), np.zeros((total, K.WALLS + n_tools, 6))
    looks = max([len(d[f"tool_pos_{i}"]) for i in range(n_tools)] + [2])
    spots, turns = np.zeros((looks, n_tools, 3)), np.zeros((looks, n_tools, 4))
    vel, spin = np.zeros((looks, n_tools, 3)), np.zeros((looks, n_tools, 3))
    for i in range(n_tools):
        spots[:, i], turns[:, i] = d[f"tool_pos_{i}"], d[f"tool_quat_{i}"]
        for j in range(looks - 1):
            q = F.multiply(turns[j + 1, i], turns[j, i] * np.array([1, -1, -1, -1]))
            vel[j, i], spin[j, i] = (spots[j + 1, i] - spots[j, i]) / every, 2 * (q[1:] if q[0] >= 0 else -q[1:]) / every

    def tools_at(first: int, many: int) -> tuple[np.ndarray, ...]:
        """Each tool's place, turn and speeds at ``many`` steps from ``first``."""
        u = np.arange(first, first + many) * dt / every
        j = np.minimum(u.astype(int), looks - 2)
        a = (u - j)[:, None, None]
        near_q = turns[j + 1] * np.where((turns[j] * turns[j + 1]).sum(axis=2, keepdims=True) < 0, -1, 1)
        q = turns[j] * (1 - a) + near_q * a
        q = (q / np.maximum(np.linalg.norm(q, axis=2, keepdims=True), 1e-12)).reshape(-1, 4)
        R = np.array([F.matrix(one) for one in q]).reshape(many, n_tools, 3, 3) if n_tools and moving else np.tile(
            np.array([F.matrix(one) for one in turns[0]]).reshape(1, n_tools, 3, 3), (many, 1, 1, 1))
        return spots[j] * (1 - a) + spots[j + 1] * a, R, vel[j], spin[j], q.reshape(many, n_tools, 4)

    moving = bool(n_tools and (np.ptp(spots, axis=0).any() or np.ptp(turns, axis=0).any()))
    taken = int(round(float(params["seconds"]) * fps))
    frames, pieces = np.full((taken + 1, total, 3), np.nan, np.float32), np.full((taken + 1, total), -1, np.int8)
    forces, places, faces = np.zeros((taken + 1, n_tools, 3)), np.zeros((taken + 1, n_tools, 3)), np.zeros((taken + 1, n_tools, 4))
    took, gravity = np.zeros((total, n_tools, 3)), M.numbers(params.get("gravity", [0, 0, -9.81]), 3, "params.gravity")
    reach, moved, compile_s, solving, done, active = 0.3 * GRAIN * step, -1.0, 0.0, time.perf_counter(), 0, 0
    enter = np.unique(np.ceil(d["when"] / dt - 1e-9).astype(np.int64))
    from_step = np.ceil(d["when"] / dt - 1e-9).astype(np.int64)
    work = 0
    for f in range(taken + 1):
        stop = min(int(round(f / fps / dt)), steps)
        since = stop - done
        while done < stop:
            now = int(np.searchsorted(from_step, done, "right"))
            if now != active:
                active, moved = now, -1.0
            later = enter[enter > done]
            many = min(stop, int(later[0]) if len(later) else stop, done + 4096) - done
            if active:
                tp, R, tv, tw, _ = tools_at(done, many)
                moved = K.run(many, 0, dt, x, v, w, r, m, mu, roll, k, active, d["domain"][:3], d["domain"][3:], gravity,
                              float(params.get("floor_friction", 0.5)), near, count, hist, wall, reach, moved, d["tool_kind"],
                              d["tool_dims"], tp, R, tv, tw, d["tool_friction"], took)
                if not compile_s:
                    compile_s = time.perf_counter() - solving
                fastest = float(np.sqrt((v[:active] ** 2).sum(axis=1).max()))
                if moved < 0 or not math.isfinite(fastest) or fastest * dt > 0.2 * step:
                    P.fail(f"the grains blew apart by {(done + many) * dt:.4f} s: keep tools and objects a grain apart at the "
                           "start, or lower params.dt", "UNSTABLE")
            work += active * many
            done += many
        frames[f, :active], pieces[f, :active] = x[:active], label[:active]
        if not f:  # what is there at time zero has not taken a step yet
            here = from_step <= 0
            frames[0, here], pieces[0, here] = x[here], label[here]
        if n_tools:
            places[f], _, _, _, faces[f] = (a[0] for a in tools_at(stop, 1))
            forces[f] = took.sum(axis=0) / max(since * dt, dt)
            took[:] = 0
    solve_s = time.perf_counter() - solving
    ran = {"cell_m": cell, "grain_m": round(GRAIN * step, 6), "dt_s": dt, "steps": steps, "threads": int(numba.get_num_threads()),
           "compile_s": round(compile_s, 2), "solve_s": round(solve_s, 2),
           "particle_steps_per_s": round(work / max(solve_s - compile_s, 1e-9))}
    return report(spec, d, frames, pieces, forces, places, faces, np.tile(np.eye(3), (total, 1, 1)), [], list(range(len(d["names"]))),
                  ran, v[:active], started)


def report(spec: Mapping[str, Any], d: Mapping[str, np.ndarray], frames: np.ndarray, pieces: np.ndarray, forces: np.ndarray,
           spots: np.ndarray, turns: np.ndarray, G: np.ndarray, cuts: list, origin: list, ran: dict, v: np.ndarray,
           started: float) -> dict[str, Any]:
    params, names = spec["params"], [str(n) for n in d["names"]]
    cell, fps = ran["cell_m"], float(params.get("fps", 30))
    step, label0, floor = cell / 2, d["label"], float(d["domain"][2])
    t, last = np.arange(len(frames)) / fps, frames[-1]
    live = np.isfinite(last[:, 0])
    ml = step ** 3 * 1e6
    J = np.abs(np.linalg.det(G.astype(float)))
    heights = np.full((len(t), len(names)), np.nan)
    rows, bad = {}, 0.0
    for i, name in enumerate(names):
        mine = label0 == i
        for k in range(len(t)):
            here = frames[k, mine]
            here = here[np.isfinite(here[:, 0])]
            if len(here) >= 20:
                heights[k, i] = spans(here, step)["height"]
        now = mine & live
        grains = int(d["stuff_model"][i]) == 2
        shape = spans(last[now].astype(float), step)
        h = heights[:, i][np.isfinite(heights[:, i])]
        row = {"particles": int(now.sum()), "volume_ml": M.rnd(now.sum() * ml, 3), **{k: M.rnd(v, 5) for k, v in shape.items()},
               "height_start": M.rnd(h[0], 5), "height_min": M.rnd(h.min(), 5),
               "recovery": M.rnd((h[-1] - h.min()) / (h[0] - h.min()), 4) if h[0] - h.min() > 0.02 * h[0] else None,
               "pieces_ml": [M.rnd(((pieces[-1] == lab) & now).sum() * ml if grains else J[(pieces[-1] == lab) & now].sum() * ml, 3)
                             for lab in range(len(origin)) if origin[lab] == i]}
        if grains:
            row["repose_deg"] = M.rnd(repose(last[now].astype(float), floor, step), 2)
        else:
            row["volume_ratio"] = M.rnd(float(J[now].mean()), 5)
            bad = max(bad, abs(float(J[now].mean()) - 1))
        rows[name] = row
    # nodes that hold more than a full cell of material: volume the elastic strain does not show as lost
    at = np.floor((last[live].astype(float) - d["domain"][:3]) / (2 * cell)).astype(np.int64)
    at -= at.min(axis=0)
    full = np.bincount(np.ravel_multi_index(at.T, at.max(axis=0) + 1)) / 64.0
    crowd = float(np.maximum(full - 1, 0).sum() / max(full.sum(), 1e-12))
    finite = bool(np.isfinite(v).all() and live.all() and np.isfinite(G).all())
    lo, hi = d["domain"][:3] - cell, d["domain"][3:] + cell
    checks = {"finite": finite, "inside_domain": bool(((last[live] >= lo) & (last[live] <= hi)).all()),
              "volume": bad <= float(params.get("volume_tolerance", 0.03))}
    speed = float(np.sqrt((v.astype(float) ** 2).sum(axis=1)).mean())
    size = np.linalg.norm(forces, axis=2)
    row = {"id": "r0", "objects": rows, "pieces": len(origin), "cuts": cuts, "crowded_fraction": M.rnd(crowd, 5),
           "speed_mean": M.rnd(speed, 5), "settled": bool(speed <= float(params.get("settle_speed", 0.02))),
           "tool_force_max_n": {str(n): M.rnd(size[:, i].max(), 4) for i, n in enumerate(d["tool_names"])},
           "tool_force_end_n": {str(n): [M.rnd(c, 4) for c in forces[-1, i]] for i, n in enumerate(d["tool_names"])},
           **M.verdict(checks)}
    arrays = {"t": t, "positions": frames, "object": label0.astype(np.int16), "piece": pieces, "object_names": d["names"],
              "height_m": heights, "tool_names": d["tool_names"], "tool_pos": spots, "tool_quat": turns, "tool_force_n": forces}
    P.OUT.mkdir(exist_ok=True)
    P.write_trace(arrays, P.OUT / "particles.npz")
    (P.OUT / "measures.json").write_text(json.dumps({"measures": ["soft"], "rows": [row]}, sort_keys=True))
    doc = {"op": "softbody.mpm", "engine": f"{'discrete elements' if d['grains'] else 'MLS-MPM'} (numba, own kernel)", "verdict": row["verdict"], "failed": row["failed"], **ran,
           "coupling": "one way", "s_solve_stage": round(time.perf_counter() - started, 2), "output_hash": P.arrays_hash(arrays).hexdigest()}
    (P.OUT / "report.json").write_text(json.dumps(doc, sort_keys=True, indent=1))
    return doc


def main(argv: list[str]) -> int:
    if len(argv) == 3 and argv[0] == "scene":
        made: dict[str, Any] = {}

        def prepare() -> dict[str, Any]:
            made.update(scene_stage(json.loads(argv[1])))
            return made
        code = P.run_verb(prepare)
        if code or not made:
            return code or 1
        sys.stdout.flush()
        os.execv(argv[2], [argv[2], "-I", os.path.abspath(__file__), "solve", made["folder"], argv[1]])
    if len(argv) == 3 and argv[0] == "solve":
        return P.run_verb(lambda: solve_stage(argv[1], json.loads(argv[2])))
    print("usage: soft_solid.py scene <spec json> <kernel python>", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
