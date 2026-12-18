"""``mesh.collision`` inside the graphics interpreter (``python.gfx``): a mesh made simulation-safe collision geometry.

``mesh_collision.py <mesh> <out> <params json>`` reads one mesh (OBJ, STL, PLY, glTF/GLB or OFF; a scene's parts are
placed by its own transforms and joined) with trimesh (MIT), scales it by ``scale``, and then does each step one way:

1. **Repair.** trimesh merges duplicate vertices, drops degenerate and repeated faces and fills simple holes. Each
   connected body becomes a manifold3d (Apache-2.0) ``Manifold`` (``Mesh.merge`` closes seams first), and the bodies
   are united with one batch boolean, so overlapping parts become one closed solid. ``out/repaired.obj`` is that solid.
   A mesh whose holes trimesh cannot fill encloses no volume, so it is refused ``MESH_NOT_WATERTIGHT`` by name.
2. **Decompose.** CoACD (MIT) splits the solid into convex hulls at the concavity ``threshold`` (default 0.05; lower is
   tighter and more hulls), at most ``max_hulls`` when given, with its own remeshing off (step 1 is the one repair) and
   a fixed seed, so the same mesh and params give the same hulls. Each hull is ``out/hulls/hull_NNN.obj``.
3. **Write MuJoCo.** ``out/collision.xml``: one free body ``part`` with a mesh geom per hull (``meshdir`` is
   ``hulls``), loadable on its own and ready to copy into a larger MJCF.
4. **Measure.** Every hull's convexity, closure and volume; coverage by Monte Carlo (``SAMPLES`` points in the solid's
   box, fixed seed; inside the solid by trimesh's ray test, which builds its triangle index with rtree (MIT), inside a
   hull by its face planes): the share of the solid's points no hull holds, and the hull volume outside the solid as a
   share of the solid's; and a MuJoCo drop: the part placed a little above a floor plane, ``DROP_S`` seconds stepped,
   its state finite, how far any hull sank into the floor, whether it fell through, and its final speed.

``out/facts.json`` (``render.collision_facts.v1``) holds it all; ``collision_check.py`` (standard library only) judges
it. A mesh that cannot be read, holds no triangles, has a coordinate that is not finite, is past ``MAX_FACES``, or
stays open after the repair is written as ``{"schema", "file", "refused": {"code", "reason"}}`` and nothing else:
``tool_run.py`` fails the call with that code and reason. A mesh that is read but misses a check exits 0 with the
failing checks named.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

SCHEMA = "render.collision_facts.v1"
#: The largest input mesh, in triangles: past it, decomposition outgrows the call's wall.
MAX_FACES = 1_000_000
#: The most hulls a call writes (``ops``' ``max_hulls`` maximum): CoACD stops merging at this many when no lower
#: ``max_hulls`` is asked, so the outputs fit the row's file count.
MAX_HULLS = 128
#: The Monte Carlo coverage: points drawn in the solid's bounding box, and the generator's seed.
SAMPLES = 20_000
SEED = 0
#: CoACD's search, fixed so a call is reproducible: its random seed, sampling resolution and tree-search iterations
#: (the last two CoACD's own defaults).
COACD_SEED = 0
COACD_RESOLUTION = 2000
COACD_MCTS_ITERATIONS = 150
#: The drop: the part's lowest point starts this share of its size above the floor, and is stepped this long.
DROP_LIFT = 0.02
DROP_S = 2.0
TIMESTEP = 0.002
#: A point within this share of the solid's diagonal of a hull's face plane counts as inside the hull.
PLANE_EPSILON = 1e-6
#: The named refusals; ``NOT_IN_IMAGE`` when this interpreter lacks a library the op needs.
REFUSALS = ("MESH_UNREADABLE", "MESH_EMPTY", "MESH_NOT_FINITE", "MESH_TOO_LARGE", "MESH_NOT_WATERTIGHT", "NOT_IN_IMAGE")


class Refused(Exception):
    """A mesh this op cannot make collision geometry from, by name (``REFUSALS``)."""

    def __init__(self, code: str, reason: str) -> None:
        super().__init__(reason)
        self.code = code


def _round(values) -> list[float]:
    return [round(float(v), 6) for v in values]


def mass_properties(vertices, faces, density: float) -> dict:
    """Mass, centre of mass and inertia about it of a closed, outward-wound triangle mesh of uniform ``density``, by
    signed tetrahedra from the origin (numpy only). The inertia is the full 3x3 tensor; ``diag`` and ``quat`` are its
    principal moments and the frame's rotation (w, x, y, z), as MuJoCo's ``<inertial>`` takes them."""
    import numpy as np  # noqa: PLC0415
    v = np.asarray(vertices, dtype=float)
    tri = v[np.asarray(faces)]
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
    vol = np.einsum("ij,ij->i", a, np.cross(b, c)) / 6.0
    volume = float(vol.sum())
    if not volume > 0:
        raise Refused("MESH_NOT_WATERTIGHT", "the solid encloses no positive volume, so it has no mass")
    com = ((a + b + c) * vol[:, None]).sum(0) / (4.0 * volume)
    # second moments of each tetrahedron (origin, a, b, c): vol/20 * (sum x_i x_j + (sum x_i)(sum x_j))
    s = a + b + c
    second = (np.einsum("n,ni,nj->ij", vol, s, s) + sum(np.einsum("n,ni,nj->ij", vol, p, p) for p in (a, b, c))) / 20.0
    mass = density * volume
    second_c = density * second - mass * np.outer(com, com)
    inertia = np.trace(second_c) * np.eye(3) - second_c
    moments, axes = np.linalg.eigh(inertia)
    if np.linalg.det(axes) < 0:
        axes[:, 0] = -axes[:, 0]
    import mujoco  # noqa: PLC0415
    quat = np.zeros(4)
    mujoco.mju_mat2Quat(quat, axes.ravel())
    return {"density": density, "volume": volume, "mass": mass, "com": _round(com), "inertia": [_round(r) for r in inertia],
            "diag": _round(np.maximum(moments, 0.0)), "quat": _round(quat)}


def fit_box(vertices) -> dict:
    """The oriented box of a hull's points along their principal axes: centre, half sizes and the rotation (w, x, y, z),
    and the share of the box the hull fills (1 for a box; about 0.52 for a sphere)."""
    import mujoco  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    v = np.asarray(vertices, dtype=float)
    mean = v.mean(0)
    _, _, rows = np.linalg.svd(v - mean, full_matrices=False)
    axes = rows.T
    if np.linalg.det(axes) < 0:
        axes[:, 2] = -axes[:, 2]
    local = (v - mean) @ axes
    lo, hi = local.min(0), local.max(0)
    quat = np.zeros(4)
    mujoco.mju_mat2Quat(quat, axes.ravel())
    return {"pos": _round(mean + axes @ ((lo + hi) / 2)), "size": _round(np.maximum((hi - lo) / 2, 1e-6)), "quat": _round(quat)}


def primitives_mjcf(boxes: list[dict], inertial: dict | None = None) -> str:
    """One free body ``part`` with a box geom per hull (``fit_box``): the cheap collision a large scene can afford."""
    geoms = "".join(f'      <geom name="box_{i:03d}" type="box" pos="{" ".join(map(repr, b["pos"]))}" '
                    f'size="{" ".join(map(repr, b["size"]))}" quat="{" ".join(map(repr, b["quat"]))}"/>\n'
                    for i, b in enumerate(boxes))
    return ('<mujoco model="primitives">\n  <worldbody>\n    <body name="part">\n      <freejoint name="part"/>\n'
            + _inertial(inertial) + geoms + "    </body>\n  </worldbody>\n</mujoco>\n")


def _inertial(props: dict | None) -> str:
    if not props:
        return ""
    return (f'      <inertial pos="{" ".join(map(repr, props["com"]))}" mass="{props["mass"]!r}" '
            f'diaginertia="{" ".join(map(repr, props["diag"]))}" quat="{" ".join(map(repr, props["quat"]))}"/>\n')


def mjcf(hulls: list[str], *, floor: bool = False, meshdir: str = "hulls", lift: float = 0.0,
         inertial: dict | None = None) -> str:
    """The MJCF of one free body ``part`` with a mesh geom per hull file (names relative to ``meshdir``); ``floor``
    adds a ground plane and the drop's timestep, for the contact measure."""
    assets = "".join(f'    <mesh name="{Path(h).stem}" file="{h}"/>\n' for h in hulls)
    geoms = "".join(f'      <geom name="{Path(h).stem}" type="mesh" mesh="{Path(h).stem}"/>\n' for h in hulls)
    ground = '    <geom name="floor" type="plane" size="0 0 1"/>\n' if floor else ""
    option = f'  <option timestep="{TIMESTEP}"/>\n' if floor else ""
    return ('<mujoco model="collision">\n'
            f'  <compiler meshdir="{meshdir}" angle="radian"/>\n{option}'
            f"  <asset>\n{assets}  </asset>\n"
            f"  <worldbody>\n{ground}"
            f'    <body name="part" pos="0 0 {float(lift)!r}">\n      <freejoint name="part"/>\n{_inertial(inertial)}{geoms}    </body>\n'
            "  </worldbody>\n</mujoco>\n")


def load(path: Path, scale: float):
    """The input as one trimesh ``Trimesh``, its transforms applied and scaled, or ``Refused``."""
    import numpy as np  # noqa: PLC0415
    import trimesh  # noqa: PLC0415

    try:
        mesh = trimesh.load(str(path), force="mesh", process=False)
    except Exception as error:  # noqa: BLE001 - any reader failure is the input's
        raise Refused("MESH_UNREADABLE",
                      f"trimesh could not read {path.name}: {type(error).__name__}: {error}"[:300]) from None
    if not isinstance(mesh, trimesh.Trimesh) or len(mesh.faces) == 0:
        raise Refused("MESH_EMPTY", f"{path.name} holds no triangles")
    if len(mesh.faces) > MAX_FACES:
        raise Refused("MESH_TOO_LARGE", f"{path.name} has {len(mesh.faces)} triangles, more than {MAX_FACES}; "
                                        "decimate it first (Blender's Decimate modifier)")
    if not np.isfinite(mesh.vertices).all():
        raise Refused("MESH_NOT_FINITE", f"{path.name} has a vertex coordinate that is not finite")
    if scale != 1.0:
        mesh.apply_scale(scale)
    return mesh


def describe(mesh) -> dict:
    """Counts, bodies, closure, (closed) volume and bounds of a trimesh mesh."""
    tight = bool(mesh.is_watertight)
    return {"faces": int(len(mesh.faces)), "vertices": int(len(mesh.vertices)),
            "bodies": int(mesh.body_count), "watertight": tight,
            "volume": round(float(mesh.volume), 9) if tight else None,
            "bounds": {"min": _round(mesh.bounds[0]), "max": _round(mesh.bounds[1]), "size": _round(mesh.extents)}}


def repair(mesh):
    """The one repair (module docstring, step 1): a closed manifold trimesh and how many bodies it united, or
    ``Refused`` ``MESH_NOT_WATERTIGHT``."""
    import manifold3d as mf  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    import trimesh  # noqa: PLC0415

    work = mesh.copy()
    work.merge_vertices()
    work.update_faces(work.nondegenerate_faces())
    work.update_faces(work.unique_faces())
    work.remove_unreferenced_vertices()
    trimesh.repair.fill_holes(work)
    solids, open_bodies = [], 0
    for body in work.split(only_watertight=False):
        piece = mf.Mesh(vert_properties=np.asarray(body.vertices, dtype=np.float32),
                        tri_verts=np.asarray(body.faces, dtype=np.uint32))
        piece.merge()
        solid = mf.Manifold(piece)
        if solid.status() != mf.Error.NoError or solid.is_empty():
            open_bodies += 1
            continue
        solids.append(solid)
    if open_bodies or not solids:
        raise Refused("MESH_NOT_WATERTIGHT",
                      f"{open_bodies} of the mesh's {open_bodies + len(solids)} bodies stay open after merging seams "
                      "and filling simple holes, so they enclose no volume to decompose; close them (Blender: Mesh > "
                      "Clean Up > Fill Holes, or rebuild the part with cad.build) and call again")
    whole = mf.Manifold.batch_boolean(solids, mf.OpType.Add) if len(solids) > 1 else solids[0]
    out = whole.to_mesh()
    repaired = trimesh.Trimesh(vertices=np.asarray(out.vert_properties)[:, :3], faces=np.asarray(out.tri_verts),
                               process=True)
    if not repaired.is_watertight or repaired.volume <= 0:
        raise Refused("MESH_NOT_WATERTIGHT", "the united solid is not a closed surface with positive volume")
    return repaired, len(solids)


def decompose(solid, threshold: float, max_hulls: int | None) -> list:
    """CoACD's convex hulls of a closed solid (module docstring, step 2), as trimesh meshes."""
    import coacd  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    import trimesh  # noqa: PLC0415

    coacd.set_log_level("error")
    parts = coacd.run_coacd(coacd.Mesh(np.asarray(solid.vertices, dtype=np.float64),
                                       np.asarray(solid.faces, dtype=np.int32)),
                            threshold=threshold, max_convex_hull=int(max_hulls) if max_hulls else MAX_HULLS,
                            preprocess_mode="off", resolution=COACD_RESOLUTION, mcts_iterations=COACD_MCTS_ITERATIONS,
                            seed=COACD_SEED)
    hulls = []
    for v, f in parts:
        h = trimesh.Trimesh(vertices=np.asarray(v), faces=np.asarray(f), process=True)
        if not h.is_convex or not h.is_watertight:
            try:
                h = h.convex_hull
            except Exception:
                continue
        if h.is_watertight and h.is_convex and float(h.volume) > 0:
            hulls.append(h)
    return hulls


def hull_facts(hull) -> dict:
    return {"vertices": int(len(hull.vertices)), "faces": int(len(hull.faces)), "convex": bool(hull.is_convex),
            "watertight": bool(hull.is_watertight), "volume": round(float(hull.volume), 9)}


def coverage(solid, hulls) -> dict:
    """The Monte Carlo coverage (module docstring, step 4): ``uncovered``, the share of the solid's points no hull
    holds, and ``excess``, the hull volume outside the solid as a share of the solid's volume."""
    import numpy as np  # noqa: PLC0415

    rng = np.random.default_rng(SEED)
    low, high = solid.bounds
    points = rng.uniform(low, high, size=(SAMPLES, 3))
    inside_solid = solid.contains(points)
    epsilon = PLANE_EPSILON * float(np.linalg.norm(high - low))
    in_hull = np.zeros(len(points), dtype=bool)
    for hull in hulls:
        normals = hull.face_normals
        offsets = np.einsum("ij,ij->i", normals, hull.triangles[:, 0, :])
        in_hull |= (points @ normals.T - offsets <= epsilon).all(axis=1)
    solid_n = int(inside_solid.sum())
    if solid_n == 0:
        return {"samples": SAMPLES, "solid_points": 0, "uncovered": 1.0, "excess": None}
    return {"samples": SAMPLES, "solid_points": solid_n,
            "uncovered": round(float((inside_solid & ~in_hull).sum()) / solid_n, 6),
            "excess": round(float((~inside_solid & in_hull).sum()) / solid_n, 6)}


def drop(hull_dir: Path, names: list[str], lowest: float, size: float) -> dict:
    """The MuJoCo drop (module docstring, step 4) of the written hulls onto a floor plane."""
    import mujoco  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415

    lift = -lowest + DROP_LIFT * size
    try:
        model = mujoco.MjModel.from_xml_string(mjcf(names, floor=True, meshdir=str(hull_dir), lift=lift))
    except Exception as error:  # noqa: BLE001 - MuJoCo's compiler names the hull it refused
        return {"compiled": False, "error": f"{type(error).__name__}: {error}"[:300], "mujoco": mujoco.__version__}
    data = mujoco.MjData(model)
    floor = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_GEOM, "floor")
    deepest, finite, steps = 0.0, True, int(round(DROP_S / model.opt.timestep))
    for _ in range(steps):
        mujoco.mj_step(model, data)
        if not (np.isfinite(data.qpos).all() and np.isfinite(data.qvel).all()):
            finite = False
            break
        for i in range(data.ncon):
            contact = data.contact[i]
            if floor in (contact.geom1, contact.geom2):
                deepest = min(deepest, float(contact.dist))
    sunk = float(data.qpos[2]) - lift if finite else None
    return {"compiled": True, "mujoco": mujoco.__version__, "seconds": DROP_S, "finite": finite,
            "penetration": round(-deepest, 9), "fell": bool(finite and sunk is not None and sunk < -size),
            "final_speed": round(float(np.linalg.norm(data.qvel[:3])), 9) if finite else None,
            "size": round(size, 9)}


def build(source: Path, out: Path, params: dict) -> dict:
    try:
        import coacd  # noqa: PLC0415
        import manifold3d  # noqa: PLC0415
        import mujoco  # noqa: F401, PLC0415
        import networkx  # noqa: F401, PLC0415 - trimesh's hole filling
        import rtree  # noqa: PLC0415
        import scipy  # noqa: F401, PLC0415 - trimesh's connected bodies
        import trimesh  # noqa: PLC0415
    except ImportError as missing:
        raise Refused("NOT_IN_IMAGE", f"this interpreter has no {missing.name}") from None

    scale = float(params.get("scale", 1.0))
    threshold = float(params.get("threshold", 0.05))
    max_hulls = params.get("max_hulls")
    mesh = load(source, scale)
    facts: dict = {"schema": SCHEMA, "file": source.name, "scale": scale,
                   "tools": {"trimesh": trimesh.__version__, "manifold3d": getattr(manifold3d, "__version__", None),
                             "coacd": getattr(coacd, "__version__", None), "rtree": rtree.__version__},
                   "input": describe(mesh)}
    started = time.monotonic()
    solid, bodies = repair(mesh)
    facts["repaired"] = {**describe(solid), "united_bodies": bodies, "file": "repaired.obj",
                         "seconds": round(time.monotonic() - started, 3)}
    solid.export(out / "repaired.obj")
    started = time.monotonic()
    hulls = decompose(solid, threshold, max_hulls)
    facts["decomposition"] = {"threshold": threshold, "max_hulls": max_hulls, "hulls": len(hulls),
                              "seconds": round(time.monotonic() - started, 3)}
    hull_dir = out / "hulls"
    hull_dir.mkdir(exist_ok=True)
    names = []
    for i, hull in enumerate(hulls):
        name = f"hull_{i:03d}.obj"
        hull.export(hull_dir / name)
        names.append(name)
    facts["hulls"] = [{"file": f"hulls/{n}", **hull_facts(h)} for n, h in zip(names, hulls)]
    density = params.get("density")
    if density is not None:
        facts["mass"] = mass_properties(solid.vertices, solid.faces, float(density))
    (out / "collision.xml").write_text(mjcf(names, inertial=facts.get("mass")))
    if params.get("primitives"):
        boxes = [fit_box(h.vertices) for h in hulls]
        for box, hull in zip(boxes, hulls):
            box["fill"] = round(float(hull.volume) / (8.0 * float(box["size"][0] * box["size"][1] * box["size"][2])), 6)
        facts["primitives"] = {"file": "primitives.xml", "boxes": boxes}
        (out / "primitives.xml").write_text(primitives_mjcf(boxes, facts.get("mass")))
    facts["mjcf"] = "collision.xml"
    started = time.monotonic()
    facts["coverage"] = {**coverage(solid, hulls), "seconds": round(time.monotonic() - started, 3)}
    size = float(max(solid.extents))
    facts["contact"] = (drop(hull_dir.resolve(), names, float(solid.bounds[0][2]), size) if names
                        else {"compiled": False, "error": "no hulls to load"})
    return facts


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("usage: mesh_collision.py <mesh> <out> <params json>", file=sys.stderr)
        return 2
    source, out, params = Path(argv[0]), Path(argv[1]), json.loads(argv[2])
    out.mkdir(parents=True, exist_ok=True)
    try:
        facts = build(source, out, params)
    except Refused as refusal:
        facts = {"schema": SCHEMA, "file": source.name, "refused": {"code": refusal.code, "reason": str(refusal)}}
    (out / "facts.json").write_text(json.dumps(facts, indent=1, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
