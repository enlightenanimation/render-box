"""``task.check``: is a task done? A goal file of plain predicates over object states, judged on the states a
simulation recorded: ``inside``, ``on_top``, ``touching``, ``open``, ``closed``, ``joint``, ``grasped``, ``upright``,
``still``, ``near``, ``filled``, ``spilled``, ``sliced`` and ``cooked``, joined by ``and``, ``or``, ``not`` and
``held``. MuJoCo C places the bodies and finds the contacts of each recorded state and steps nothing; the last four
read what another solver wrote (particles or pieces, a temperature over time). NumPy; SciPy for ``sliced``.

The goal file: ``{"goal": node, "when": "final" | "ever" | "always" | seconds, "samples": [indices]}``. A node is
``{"and": [...]}``, ``{"or": [...]}``, ``{"not": node}``, ``{"held": {"seconds": s, "of": node}}`` (true through the last ``s``
seconds) or an atom ``{"is": name, ...}``. A thing is a body name; a body's own parts count as the body."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
SAMPLES_MAX, ATOMS_MAX, POINTS_MAX = 20_000, 64, 2_000_000

#: Each predicate's required and optional fields, with the optional ones' defaults.
ATOMS: dict[str, tuple[tuple[str, ...], dict[str, Any]]] = {
    "inside": (("a", "region"), {"share": 1.0, "gap": 0.002}),
    "on_top": (("a", "b"), {"gap": 0.002}),
    "touching": (("a", "b"), {"gap": 0.002}),
    "open": (("joint",), {"share": 0.9}),
    "closed": (("joint",), {"share": 0.05}),
    "joint": (("joint",), {"lo": None, "hi": None}),
    "grasped": (("a", "fingers"), {"gap": 0.002, "lifted": True}),
    "upright": (("a",), {"degrees": 15.0}),
    "still": (("a",), {"speed": 0.01, "spin": 0.1}),
    "near": (("a", "b"), {"within": None}),
    "filled": (("region",), {"lo": 0.0, "hi": None, "of": "particles", "gap": 0.001}),
    "spilled": (("regions",), {"hi": 0.05, "below": None, "gap": 0.001}),
    "sliced": ((), {"pieces": 2, "link": None, "min_share": 0.05, "bodies": None}),
    "cooked": (("series",), {"at_least": None, "seconds": 0.0, "at_most": None})}
#: The predicates that read another solver's particles.
POINT_ATOMS = ("filled", "spilled")


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The input gave no verdict worth using."""


def _load(name: str) -> dict[str, Any]:
    try:
        doc = json.loads(Path(name).read_text())
    except (OSError, ValueError) as error:
        raise Refusal(f"{name} is not a readable JSON file: {error}") from None
    if not isinstance(doc, dict):
        raise Refusal(f"{name} holds one JSON object")
    return doc


def read_goal(doc: Mapping[str, Any]) -> list[dict[str, Any]]:
    """The goal's atoms in reading order, each with its defaults filled in; a goal that names an unknown predicate or
    leaves out a field is refused by what to write instead."""
    atoms: list[dict[str, Any]] = []

    def walk(node: Any, where: str) -> None:
        if not isinstance(node, dict):
            raise Refusal(f"{where} is an object: and, or, not, held, or an atom with is")
        for key in ("and", "or"):
            if key in node:
                if len(node) != 1 or not isinstance(node[key], list) or not node[key]:
                    raise Refusal(f"{where}.{key} is a list of at least one node, alone in its object")
                for i, part in enumerate(node[key]):
                    walk(part, f"{where}.{key}[{i}]")
                return
        if "not" in node:
            return walk(node["not"], f"{where}.not")
        if "held" in node:
            held = node["held"]
            if not isinstance(held, dict) or not _number(held.get("seconds")) or held["seconds"] < 0 or "of" not in held:
                raise Refusal(f"{where}.held is {{seconds, of}}: how long the node of stayed true")
            return walk(held["of"], f"{where}.held.of")
        kind = node.get("is")
        if kind not in ATOMS:
            raise Refusal(f"{where}: is names one of {', '.join(ATOMS)}")
        need, extra = ATOMS[kind]
        missing = [k for k in need if k not in node]
        unknown = sorted(set(node) - {"is", *need, *extra})
        if missing or unknown:
            raise Refusal(f"{where}: {kind} takes {', '.join([*need, *extra]) or 'no field'}"
                          + (f"; it lacks {missing[0]}" if missing else f"; it has no {unknown[0]}"))
        for k, v in extra.items():
            node.setdefault(k, v)
        for k in ("share", "gap", "degrees", "speed", "spin", "min_share", "pieces", "seconds"):
            if k in node and (not _number(node[k]) or node[k] < 0):
                raise Refusal(f"{where}: {k} is a number of at least 0")
        for k in ("lo", "hi", "within", "link", "at_least", "at_most", "below"):
            if node.get(k) is not None and not _number(node[k]):
                raise Refusal(f"{where}: {k} is a number")
        if kind == "near" and node["within"] is None:
            raise Refusal(f"{where}: near takes within, the distance in metres")
        if kind == "joint" and node["lo"] is None and node["hi"] is None:
            raise Refusal(f"{where}: joint takes lo, hi or both, in radians or metres")
        if kind == "cooked" and node["at_least"] is None:
            raise Refusal(f"{where}: cooked takes at_least, the temperature its series must reach, in the series' unit")
        if kind == "sliced" and node["bodies"] is None and node["link"] is None:
            raise Refusal(f"{where}: sliced takes link (the largest gap in metres between neighbours of one piece) for "
                          "particles, or bodies (a name prefix) for rigid pieces")
        for k in ("fingers", "regions"):
            if k in need and (not isinstance(node[k], list) or len(node[k]) < (2 if k == "fingers" else 1)):
                raise Refusal(f"{where}: {k} is a list" + (" of at least two finger bodies" if k == "fingers" else " of region sites"))
        node["id"] = f"{len(atoms)}:{kind}"
        atoms.append(node)

    if "goal" not in doc:
        raise Refusal("the goal file holds goal, and optionally when and samples")
    walk(doc["goal"], "goal")
    if len(atoms) > ATOMS_MAX:
        raise Refusal(f"the goal has {len(atoms)} predicates; at most {ATOMS_MAX}")
    when = doc.get("when", "final")
    if when not in ("final", "ever", "always") and not _number(when):
        raise Refusal("when is final, ever, always or a time in seconds")
    return atoms


def _number(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


# -- the states ----------------------------------------------------------------------------------------------------

def read_states(name: str, row: Any, np: Any) -> tuple[Any, Any, Any, str]:
    """``(t, qpos, qvel, row id)`` of one row of a physics.run trace, or of one physics.control answer."""
    if name.lower().endswith(".json"):
        doc = _load(name)
        if "qpos" not in doc:
            raise Refusal(f"{name} holds no qpos: give physics.control's out/obs.json or physics.run's out/rows.npz")
        qpos = np.asarray(doc["qpos"], float)[None]
        qvel = np.asarray(doc.get("qvel") or np.zeros(0), float)[None]
        return np.asarray([float(doc.get("time", 0.0))]), qpos, qvel, "observation"
    try:
        with np.load(name, allow_pickle=False) as z:
            held = {k: z[k] for k in ("row_id", "t", "qpos", "qvel") if k in z.files}
    except (OSError, ValueError) as error:
        raise Refusal(f"{name} is not a readable .npz: {error}") from None
    if len(held) != 4:
        raise Refusal(f"{name} is physics.run's or physics.batch's out/rows.npz, with row_id, t, qpos and qvel")
    if not 0 <= row < len(held["row_id"]):
        raise Refusal(f"params.row is 0 to {len(held['row_id']) - 1}")
    return held["t"].astype(float), held["qpos"][row].astype(float), held["qvel"][row].astype(float), str(held["row_id"][row])


def read_points(name: str, row: int, np: Any) -> tuple[Any, Any]:
    """``(t, positions [sample, n, 3])`` another solver wrote: an .npz with positions and t (points or xyz will do)."""
    try:
        with np.load(name, allow_pickle=False) as z:
            key = next((k for k in ("positions", "points", "xyz") if k in z.files), None)
            if key is None or "t" not in z.files:
                raise Refusal(f"{name} holds positions [sample, particle, 3] and t")
            pos, t = z[key], z["t"].astype(float)
    except (OSError, ValueError) as error:
        raise Refusal(f"{name} is not a readable .npz: {error}") from None
    if pos.ndim == 4:
        if row >= len(pos):
            raise Refusal(f"{name} has {len(pos)} rows; params.row is {row}")
        pos = pos[row]
    if pos.ndim != 3 or pos.shape[2] != 3 or len(pos) != len(t) or not pos.shape[1]:
        raise Refusal(f"{name}: positions has shape {tuple(pos.shape)}, not [{len(t)} samples, particles, 3]")
    return t, pos


def read_series(name: str, np: Any) -> dict[str, tuple[Any, Any]]:
    """Named curves over time: ``{"t": [...], "steak_core": [...]}``."""
    doc = _load(name)
    try:
        t = np.asarray(doc.pop("t"), float)
        out = {k: (t, np.asarray(v, float)) for k, v in doc.items() if isinstance(v, list)}
    except (KeyError, ValueError, TypeError):
        raise Refusal(f"{name} holds t and one list of numbers a named curve") from None
    if t.ndim != 1 or not len(t) or np.any(np.diff(t) <= 0) or any(v.shape != t.shape for _, v in out.values()):
        raise Refusal(f"{name}: t rises, and every curve has one value a time")
    return out


# -- the measures of pure geometry (no MuJoCo, tested by hand-made numbers) ------------------------------------------

def inside_shape(kind: str, size: Any, local: Any, np: Any) -> Any:
    """Which ``local`` points (in the region's own frame) lie in a box, cylinder, sphere, ellipsoid or capsule."""
    if kind == "box":
        return np.all(np.abs(local) <= size, axis=1)
    if kind == "cylinder":
        return (np.hypot(local[:, 0], local[:, 1]) <= size[0]) & (np.abs(local[:, 2]) <= size[1])
    if kind == "ellipsoid":
        return np.sum((local / size) ** 2, axis=1) <= 1
    along = np.clip(local[:, 2], -size[1], size[1]) if kind == "capsule" else 0.0
    return local[:, 0] ** 2 + local[:, 1] ** 2 + (local[:, 2] - along) ** 2 <= size[0] ** 2


def region_volume(kind: str, size: Any) -> float:
    if kind == "box":
        return float(8 * size[0] * size[1] * size[2])
    if kind == "cylinder":
        return float(2 * math.pi * size[0] ** 2 * size[1])
    if kind == "ellipsoid":
        return float(4 / 3 * math.pi * size[0] * size[1] * size[2])
    return float(4 / 3 * math.pi * size[0] ** 3 + (2 * math.pi * size[0] ** 2 * size[1] if kind == "capsule" else 0.0))


def pieces(points: Any, link: float, min_share: float, np: Any) -> list[float]:
    """The shares of the connected groups of ``points`` whose neighbours are within ``link``, largest first, without
    the crumbs under ``min_share``."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree

    pairs = cKDTree(points).query_pairs(link, output_type="ndarray")
    n = len(points)
    graph = coo_matrix((np.ones(len(pairs), dtype=np.int8), (pairs[:, 0], pairs[:, 1])), shape=(n, n))
    counts = np.bincount(connected_components(graph, directed=False)[1]) / n
    return sorted((float(c) for c in counts if c >= min_share), reverse=True)


def held_above(t: Any, v: Any, level: float, until: float, np: Any) -> float:
    """The longest unbroken time, up to ``until``, that the curve stood at or above ``level`` (straight lines between
    its samples)."""
    best = run = 0.0
    if until <= t[0]:
        return 0.0
    keep = t < until
    ts = np.append(t[keep], min(until, t[-1]))
    vs = np.append(v[keep], np.interp(ts[-1], t, v))
    for a, b, va, vb in zip(ts, ts[1:], vs, vs[1:]):
        if va >= level and vb >= level:
            run += b - a
            best = max(best, run)
        elif va >= level or vb >= level:
            part = (b - a) * (max(va, vb) - level) / abs(vb - va)
            if va >= level:                                    # it falls through the level: the run ends here
                best, run = max(best, run + part), 0.0
            else:                                              # it rises through the level: a run starts
                run = part
                best = max(best, run)
        else:
            run = 0.0
    return float(best)


# -- the scene -----------------------------------------------------------------------------------------------------

class Scene:
    """The model at one recorded state. Names are checked once, so a goal that misspells one is refused before the
    first state is read."""

    def __init__(self, path: str, np: Any, mujoco: Any, gap: float = 0.002) -> None:
        self.np, self.mj = np, mujoco
        try:
            self.model = mujoco.MjModel.from_xml_path(path)
        except ValueError as error:
            raise Refusal(f"params.model does not load in MuJoCo: {str(error)[:300]}") from None
        # contacts are listed while two shapes are within a gap, and nothing is stepped, so a wider margin pushes nothing
        self.model.geom_margin[:] = np.maximum(self.model.geom_margin, gap)
        self.data = mujoco.MjData(self.model)
        self.trees: dict[int, frozenset[int]] = {}

    def id(self, kind: str, name: Any) -> int:
        found = self.mj.mj_name2id(self.model, getattr(self.mj.mjtObj, f"mjOBJ_{kind.upper()}"), str(name))
        if found < 0:
            count = {"body": self.model.nbody, "site": self.model.nsite, "joint": self.model.njnt}[kind]
            names = [self.name(kind, i) for i in range(count)]
            near = [n for n in names if n and (str(name).lower() in n.lower() or n.lower() in str(name).lower())]
            raise Refusal(f"the model has no {kind} {name!r}; it has {', '.join((near or [n for n in names if n])[:12]) or 'none'}")
        return found

    def name(self, kind: str, i: int) -> str:
        return self.mj.mj_id2name(self.model, getattr(self.mj.mjtObj, f"mjOBJ_{kind.upper()}"), i) or ""

    def tree(self, body: int) -> frozenset[int]:
        """``body`` and every body below it; the world is only its own shapes (the floor)."""
        if body == 0:
            return frozenset({0})
        if body not in self.trees:
            held = {body}
            for i in range(body + 1, self.model.nbody):        # a parent's index is below its children's
                if int(self.model.body_parentid[i]) in held:
                    held.add(i)
            self.trees[body] = frozenset(held)
        return self.trees[body]

    def put(self, qpos: Any, qvel: Any) -> None:
        self.data.qpos[:] = qpos
        self.data.qvel[:] = qvel if len(qvel) == self.model.nv else 0.0
        self.mj.mj_fwdPosition(self.model, self.data)
        self.mj.mj_fwdVelocity(self.model, self.data)

    def region(self, name: Any) -> tuple[str, Any, Any, Any]:
        """A site as a region: its shape, sizes, centre and turn."""
        s = self.id("site", name)
        kind = str(self.mj.mjtGeom(int(self.model.site_type[s])).name)[7:].lower()
        return kind, self.model.site_size[s], self.data.site_xpos[s], self.data.site_xmat[s].reshape(3, 3)

    def share_in(self, region: Any, points: Any, gap: float = 0.0) -> float:
        """The share of ``points`` in the region grown by ``gap``: a body at rest is pressed a little into the floor it
        shares with the region, so its lowest corners lie just outside."""
        return float(self.np.mean(self.in_region(region, points, gap)))

    def in_region(self, region: Any, points: Any, gap: float) -> Any:
        """Which ``points`` lie in the region grown by ``gap``. Liquid that lies against a wall needs it too: a particle's
        centre comes to rest a fraction of a millimetre past the ideal one."""
        kind, size, centre, turn = self.region(region)
        size = size + (gap if kind in ("box", "cylinder", "ellipsoid") else self.np.array([gap, 0.0, 0.0]))
        return inside_shape(kind, size, (points - centre) @ turn, self.np)

    def corners(self, body: int) -> Any:
        """The corners of the boxes round the body's shapes, in the world."""
        np, held, out = self.np, self.tree(body), []
        signs = np.array([[i, j, k] for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)], float)
        for g in range(self.model.ngeom):
            if int(self.model.geom_bodyid[g]) in held and int(self.model.geom_type[g]) != int(self.mj.mjtGeom.mjGEOM_PLANE):
                box = self.model.geom_aabb[g]
                out.append((box[:3] + signs * box[3:]) @ self.data.geom_xmat[g].reshape(3, 3).T + self.data.geom_xpos[g])
        return np.concatenate(out) if out else self.data.xpos[body][None]

    def touches(self, a: int, b: int | None, gap: float) -> list[tuple[Any, Any, int]]:
        """The contacts of ``a``'s shapes with ``b``'s (any other's for None): the normal pointing out of the other and
        into ``a``, the point, and the other's body."""
        mine, theirs = self.tree(a), self.tree(b) if b is not None else None
        out = []
        for i in range(self.data.ncon):
            c = self.data.contact[i]
            if c.dist > gap or min(c.geom1, c.geom2) < 0:
                continue
            one, two = int(self.model.geom_bodyid[c.geom1]), int(self.model.geom_bodyid[c.geom2])
            for me, other, sign in ((two, one, 1.0), (one, two, -1.0)):      # MuJoCo's normal points from geom1 to geom2
                if me in mine and other not in mine and (theirs is None or other in theirs):
                    out.append((sign * self.np.array(c.frame[:3]), self.np.array(c.pos), other))
        return out

    def joint_share(self, name: Any) -> tuple[float, float]:
        """How far a joint stands from its closed end (0, or the end nearest it) toward its far end, 0 to 1, and its value."""
        j = self.id("joint", name)
        if int(self.model.jnt_type[j]) not in (int(self.mj.mjtJoint.mjJNT_HINGE), int(self.mj.mjtJoint.mjJNT_SLIDE)):
            raise Refusal(f"joint {name!r} is no hinge or slide")
        lo, hi = (float(v) for v in self.model.jnt_range[j])
        q = float(self.data.qpos[self.model.jnt_qposadr[j]])
        if not self.model.jnt_limited[j] or hi <= lo:
            raise Refusal(f"joint {name!r} has no range to be open or closed in: give the model a range, or use the predicate joint")
        shut = min(max(0.0, lo), hi)
        far = hi if hi - shut >= shut - lo else lo
        if lo < shut < hi:                                     # a leaf that swings both ways: the side it stands on
            far = hi if q >= shut else lo
        return abs(q - shut) / abs(far - shut), q


def value(scene: Scene | None, atom: Mapping[str, Any], clock: float, feed: Mapping[str, Any], np: Any) -> tuple[bool, dict[str, Any]]:
    """Whether one predicate holds at ``clock``, with the numbers it was judged by."""
    kind = atom["is"]
    if kind == "cooked":
        curves = feed["series"]
        if atom["series"] not in curves:
            raise Refusal(f"params.series has no curve {atom['series']!r}; it has {', '.join(sorted(curves)) or 'none'}")
        t, v = curves[atom["series"]]
        time_above = held_above(t, v, atom["at_least"], clock, np)
        past = v[t <= clock]
        peak = float(max(past.max(), np.interp(clock, t, v))) if len(past) else float(v[0])
        ok = time_above >= atom["seconds"] - 1e-9 and peak >= atom["at_least"] and (atom["at_most"] is None or peak <= atom["at_most"])
        return ok, {"held_s": round(time_above, 4), "peak": round(peak, 4)}
    if kind == "sliced":
        if atom["bodies"] is not None:
            m = scene.model
            found = [i for i in range(m.nbody) if scene.name("body", i).startswith(str(atom["bodies"]))]
            if not found:
                raise Refusal(f"the model has no body whose name starts with {atom['bodies']!r}")
            left, groups = set(found), 0
            while left:                                        # pieces that touch are still one
                groups += 1
                edge = [left.pop()]
                while edge:
                    near = {o for _, _, o in scene.touches(edge.pop(), None, 0.0005)} & left
                    left -= near
                    edge += near
            return groups >= atom["pieces"], {"pieces": groups}
        shares = pieces(feed["points"], atom["link"], atom["min_share"], np)
        return len(shares) >= atom["pieces"], {"pieces": len(shares), "shares": [round(s, 4) for s in shares[:8]]}
    if kind == "filled":
        shape, size, *_ = scene.region(atom["region"])
        share = scene.share_in(atom["region"], feed["points"], atom["gap"])
        if atom["of"] == "region":
            if feed["particle_ml"] is None:
                raise Refusal("filled of region needs params.particle_ml, one particle's volume")
            share = share * len(feed["points"]) * feed["particle_ml"] * 1e-6 / region_volume(shape, size)
        elif atom["of"] != "particles":
            raise Refusal("filled: of is particles (the share of all of them) or region (the share of the region's volume)")
        return share >= atom["lo"] - 1e-9 and (atom["hi"] is None or share <= atom["hi"] + 1e-9), {"share": round(share, 5)}
    if kind == "spilled":
        points = feed["points"]
        out = np.ones(len(points), dtype=bool)
        for name in atom["regions"]:
            out &= ~scene.in_region(name, points, atom["gap"])
        if atom["below"] is not None:                          # a stream still in the air is no spill
            out &= points[:, 2] < atom["below"]
        share = float(out.mean())
        return share <= atom["hi"] + 1e-9, {"share": round(share, 5)}
    if kind in ("open", "closed", "joint"):
        if kind == "joint":
            j = scene.id("joint", atom["joint"])
            q = float(scene.data.qpos[scene.model.jnt_qposadr[j]])
            return (atom["lo"] is None or q >= atom["lo"]) and (atom["hi"] is None or q <= atom["hi"]), {"value": round(q, 5)}
        share, q = scene.joint_share(atom["joint"])
        return (share >= atom["share"] if kind == "open" else share <= atom["share"]), {"share": round(share, 4), "value": round(q, 5)}
    a = scene.id("body", atom["a"])
    if kind == "inside":
        share = scene.share_in(atom["region"], scene.corners(a) if atom["share"] > 0 else scene.data.xipos[a][None], atom["gap"])
        # share 0 asks only that the thing's centre of mass is in; 1 that every corner of its boxes is
        ok = share >= atom["share"] - 1e-9 if atom["share"] > 0 else share == 1.0
        return ok, {"share": round(share, 4)}
    if kind == "upright":
        lean = math.degrees(math.acos(max(-1.0, min(1.0, float(scene.data.xmat[a].reshape(3, 3)[2, 2])))))
        return lean <= atom["degrees"], {"degrees": round(lean, 3)}
    if kind == "still":
        speed = np.zeros(6)
        scene.mj.mj_objectVelocity(scene.model, scene.data, scene.mj.mjtObj.mjOBJ_BODY, a, speed, 0)
        spin, move = float(np.linalg.norm(speed[:3])), float(np.linalg.norm(speed[3:]))
        return move <= atom["speed"] and spin <= atom["spin"], {"speed": round(move, 5), "spin": round(spin, 5)}
    if kind == "grasped":
        hold = [n for f in atom["fingers"] for n, _, _ in scene.touches(a, scene.id("body", f), atom["gap"])]
        fingers = [f for f in atom["fingers"] if scene.touches(a, scene.id("body", f), atom["gap"])]
        # two fingers press from opposite sides: some pair of their normals points more than 120 degrees apart
        pinch = min((float(p @ q) for p in hold for q in hold), default=1.0)
        hands = frozenset().union(*(scene.tree(scene.id("body", f)) for f in atom["fingers"]))
        rests = [scene.name("body", o) or "world" for n, _, o in scene.touches(a, None, atom["gap"]) if o not in hands and n[2] > 0.5]
        ok = len(fingers) >= 2 and pinch <= -0.5 and not (atom["lifted"] and rests)
        return ok, {"fingers": len(fingers), "opposed": round(-pinch, 3), "rests_on": sorted(set(rests))[:4]}
    b = scene.id("body", atom["b"])
    if kind == "near":
        gap = float(np.linalg.norm(scene.data.xipos[a] - scene.data.xipos[b]))
        return gap <= atom["within"], {"distance": round(gap, 5)}
    met = scene.touches(a, b, atom["gap"])
    if kind == "touching":
        return bool(met), {"contacts": len(met)}
    # on top: b pushes a up through a contact, below a's own centre of mass
    under = [p for n, p, _ in met if n[2] > 0.5 and p[2] < scene.data.xipos[a][2] + 1e-6]
    return bool(under), {"contacts": len(met), "from_below": len(under)}


def judge(node: Mapping[str, Any], truth: Mapping[str, Any], t: Any, np: Any) -> Any:
    """The node's truth at every sample, from its atoms' (``truth[id]``, one value a sample)."""
    if "and" in node:
        return np.all([judge(p, truth, t, np) for p in node["and"]], axis=0)
    if "or" in node:
        return np.any([judge(p, truth, t, np) for p in node["or"]], axis=0)
    if "not" in node:
        return ~judge(node["not"], truth, t, np)
    if "held" in node:
        inner, need = judge(node["held"]["of"], truth, t, np), node["held"]["seconds"]
        out, since = np.zeros(len(t), dtype=bool), None
        for i, ok in enumerate(inner):
            since = (t[i] if since is None else since) if ok else None
            out[i] = since is not None and t[i] - since >= need - 1e-9
        return out
    return np.asarray(truth[node["id"]], dtype=bool)


def blame(node: Mapping[str, Any], want: bool, truth: Mapping[str, Any], t: Any, at: int, np: Any) -> list[str]:
    """The atoms that keep ``node`` from being ``want`` at sample ``at``: under ``not``, the ones that hold."""
    if bool(judge(node, truth, t, np)[at]) == want:
        return []
    if "not" in node:
        return blame(node["not"], not want, truth, t, at, np)
    if "held" in node:                 # true at this sample, but not for long enough: its own atoms are named
        inner = node["held"]["of"]
        return blame(inner, want, truth, t, at, np) or [a for a in _ids(inner)]
    if "and" in node or "or" in node:
        return [a for part in node.get("and") or node["or"] for a in blame(part, want, truth, t, at, np)]
    return [node["id"]]


def _ids(node: Mapping[str, Any]) -> list[str]:
    inner = [node["not"]] if "not" in node else [node["held"]["of"]] if "held" in node else node.get("and") or node.get("or")
    return [a for part in inner for a in _ids(part)] if inner else [node["id"]]


def spans(t: Any, ok: Any) -> list[list[float]]:
    """``[[from, to], ...]``: the times between which samples in a row are true."""
    out: list[list[float]] = []
    for i, yes in enumerate(ok):
        if yes and i and ok[i - 1]:
            out[-1][1] = round(float(t[i]), 5)
        elif yes:
            out.append([round(float(t[i]), 5)] * 2)
    return out


def check(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    try:
        import mujoco
        import numpy as np
    except ImportError as error:
        raise Absent(f"task.check needs MuJoCo and NumPy: {error}") from None
    doc = _load(str(params["goal"]))
    atoms = read_goal(doc)
    row = int(params.get("row", 0))
    scene = Scene(str(params["model"]), np, mujoco, max(float(a.get("gap", 0.0)) for a in atoms))
    t, qpos, qvel, row_id = read_states(str(params["trace"]), row, np)
    if qpos.shape[1] != scene.model.nq:
        raise Refusal(f"the trace's states have {qpos.shape[1]} positions and the model {scene.model.nq}: give the model the trace was made with")
    kinds = {a["is"] for a in atoms}
    wants_points = bool(kinds & set(POINT_ATOMS)) or any(a["is"] == "sliced" and a["bodies"] is None for a in atoms)
    if wants_points and "points" not in params:
        raise Refusal("filled, spilled and sliced by link read params.points, an .npz of positions [sample, particle, 3] and t")
    if "cooked" in kinds and "series" not in params:
        raise Refusal("cooked reads params.series, a .json of t and one list of temperatures a named curve")
    points = read_points(str(params["points"]), row, np) if wants_points else None
    feed: dict[str, Any] = {"series": read_series(str(params["series"]), np) if "cooked" in kinds else {}, "points": None,
                            "particle_ml": params.get("particle_ml")}
    picked = doc.get("samples")
    if picked is not None and not (isinstance(picked, list) and picked and all(type(i) is int and 0 <= i < len(t) for i in picked)
                                   and picked == sorted(set(picked))):
        raise Refusal(f"samples lists the trace's samples to judge, rising, each 0 to {len(t) - 1}")
    index = np.asarray(picked if picked is not None else range(len(t)))
    when = doc.get("when", "final")
    if len(index) > SAMPLES_MAX:
        raise Refusal(f"{len(index)} samples; at most {SAMPLES_MAX}: name samples, or record with a larger stride")
    if points is not None and len(index) * points[1].shape[1] > 200 * POINTS_MAX:
        raise Refusal("too many particles times samples: name fewer samples")
    truth: dict[str, list[bool]] = {a["id"]: [] for a in atoms}
    numbers: dict[str, list[dict[str, Any]]] = {a["id"]: [] for a in atoms}
    drift = 0.0
    for i in index:
        if not np.isfinite(qpos[i]).all():
            raise Failure(f"the state at {t[i]:.4f} s is not finite: the simulation diverged, so there is nothing to judge")
        scene.put(qpos[i], qvel[i])
        if points is not None:
            k = int(np.argmin(np.abs(points[0] - t[i])))
            drift = max(drift, float(abs(points[0][k] - t[i])))
            feed["points"] = points[1][k]
            if not np.isfinite(feed["points"]).all():
                raise Failure(f"the particles at {points[0][k]:.4f} s are not all finite")
        for a in atoms:
            ok, facts = value(scene, a, float(t[i]), feed, np)
            truth[a["id"]].append(bool(ok))
            numbers[a["id"]].append(facts)
    if drift > float(params.get("sync_s", 0.05)):
        raise Failure(f"the particles' nearest sample is {drift:.3f} s from a state: record both at the same times, or raise params.sync_s")
    times = t[index]
    goal = judge(doc["goal"], truth, times, np)
    if when == "final":
        at, done = len(times) - 1, bool(goal[-1])
    elif when == "ever":
        at, done = int(np.argmax(goal)) if goal.any() else len(times) - 1, bool(goal.any())
    elif when == "always":
        at, done = int(np.argmin(goal)) if not goal.all() else len(times) - 1, bool(goal.all())
    else:
        at = int(np.argmin(np.abs(times - when)))
        done = bool(goal[at])
        if abs(times[at] - when) > float(params.get("sync_s", 0.05)):
            raise Refusal(f"when is {when} s and the nearest judged state is at {times[at]:.4f} s")
    report = {"op": "task.check", "row": row_id, "when": when, "success": done, "judged_at_s": round(float(times[at]), 5),
              "samples": len(times), "goal_true": spans(times, goal),
              "first_true_s": round(float(times[int(np.argmax(goal))]), 5) if goal.any() else None,
              "predicates": [{**{k: v for k, v in a.items() if k != "id" and v is not None}, "id": a["id"], "holds": truth[a["id"]][at],
                              "numbers": numbers[a["id"]][at], "true": spans(times, truth[a["id"]])} for a in atoms],
              "failing": blame(doc["goal"], True, truth, times, at, np)}
    if "labels" in params:
        report["agreement"] = agree(_load(str(params["labels"])), atoms, truth, goal, index, np)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "task.json").write_text(json.dumps(report, indent=1) + "\n")
    with (OUT / "samples.csv").open("w") as f:
        f.write(",".join(["sample", "t", "goal", *(a["id"] for a in atoms)]) + "\n")
        for n, i in enumerate(index):
            f.write(",".join([str(int(i)), f"{times[n]:.5f}", str(int(goal[n])), *(str(int(truth[a["id"]][n])) for a in atoms)]) + "\n")
    return {"success": done, "judged_at_s": report["judged_at_s"], "predicates": len(atoms), "failing": len(report["failing"]),
            **({"agreement": report["agreement"]["share"]} if "agreement" in report else {})}


def agree(labels: Mapping[str, Any], atoms: list, truth: Mapping[str, Any], goal: Any, index: Any, np: Any) -> dict[str, Any]:
    """How far the verdicts match a person's: ``{"goal": {"<sample>": true}, "<n>:<predicate>": {...}}``."""
    held, same, wrong = {"goal": goal, **truth}, 0, []
    where = {int(i): n for n, i in enumerate(index)}
    total = 0
    for key, marks in labels.items():
        if key not in held or not isinstance(marks, dict):
            raise Refusal(f"labels has {key!r}; it marks goal, or a predicate by its place and name ({', '.join(a['id'] for a in atoms)})")
        for sample, mark in marks.items():
            if not str(sample).isdigit() or int(sample) not in where or not isinstance(mark, bool):
                raise Refusal(f"labels.{key}: each mark is a judged sample's number and true or false")
            total += 1
            if bool(held[key][where[int(sample)]]) == mark:
                same += 1
            else:
                wrong.append({"what": key, "sample": int(sample), "label": mark})
    if not total:
        raise Refusal("labels marks no sample")
    return {"labels": total, "share": round(same / total, 4), "differ": wrong[:50]}
