"""``physics.compose``: a task scene for a robot from a fixture library. The call's scene file places fixtures (tables,
shelves, bins, a conveyor, a pallet rack, guard panels, and articulated furniture: a cabinet with a hinged door, a
drawer unit, a door in a frame, a box with a lid) and terrain height fields (rough, steps, slope, stairs), loose objects that stand on the fixtures' support surfaces, cameras
that look at a point and, if named, a robot file to include. It writes the MuJoCo scene (MJCF), a reset distribution
of object poses that do not overlap, and a report of every fixture's surfaces and joints. Settling and the success
test are physics.run's and physics.control's: this file writes the scene and samples it. Standard library only."""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
RESETS_MAX, OBJECTS_MAX, FIXTURES_MAX, TRIES = 1000, 64, 32, 400


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The scene gave no result worth using."""


def _box(name: str, center: tuple[float, float, float], half: tuple[float, float, float]) -> dict[str, Any]:
    return {"name": name, "pos": center, "half": half}


def _table(d: Mapping[str, float]) -> dict[str, Any]:
    w, dep, h, t = d.get("width", 1.2), d.get("depth", 0.8), d.get("height", 0.75), 0.04
    legs = [_box(f"leg{i}", (sx * (w / 2 - 0.04), sy * (dep / 2 - 0.04), (h - t) / 2), (0.025, 0.025, (h - t) / 2))
            for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))]
    return {"geoms": [_box("top", (0, 0, h - t / 2), (w / 2, dep / 2, t / 2)), *legs], "parts": [],
            "supports": [{"name": "top", "center": (0, 0), "half": (w / 2, dep / 2), "z": h}], "footprint": (w / 2, dep / 2)}


def _shelf(d: Mapping[str, float]) -> dict[str, Any]:
    w, dep, h, n, t = d.get("width", 0.9), d.get("depth", 0.4), d.get("height", 1.8), int(d.get("levels", 4)), 0.02
    geoms = [_box("side_l", (-w / 2, 0, h / 2), (t / 2, dep / 2, h / 2)), _box("side_r", (w / 2, 0, h / 2), (t / 2, dep / 2, h / 2)),
             _box("back", (0, dep / 2, h / 2), (w / 2, t / 2, h / 2))]
    supports = []
    for i in range(n):
        z = 0.1 + i * (h - 0.15) / max(n - 1, 1)
        geoms.append(_box(f"board{i}", (0, 0, z - t / 2), (w / 2 - t, dep / 2, t / 2)))
        supports.append({"name": f"level{i}", "center": (0, 0), "half": (w / 2 - t, dep / 2), "z": z})
    return {"geoms": geoms, "parts": [], "supports": supports, "footprint": (w / 2 + t, dep / 2 + t)}


def _bin(d: Mapping[str, float]) -> dict[str, Any]:
    w, dep, h, t = d.get("width", 0.4), d.get("depth", 0.3), d.get("height", 0.15), 0.01
    geoms = [_box("floor", (0, 0, t / 2), (w / 2, dep / 2, t / 2)),
             _box("wall_n", (0, dep / 2, h / 2), (w / 2, t / 2, h / 2)), _box("wall_s", (0, -dep / 2, h / 2), (w / 2, t / 2, h / 2)),
             _box("wall_e", (w / 2, 0, h / 2), (t / 2, dep / 2, h / 2)), _box("wall_w", (-w / 2, 0, h / 2), (t / 2, dep / 2, h / 2))]
    return {"geoms": geoms, "parts": [], "supports": [{"name": "inside", "center": (0, 0), "half": (w / 2 - t, dep / 2 - t), "z": t}],
            "footprint": (w / 2, dep / 2)}


def _conveyor(d: Mapping[str, float]) -> dict[str, Any]:
    length, w, h = d.get("length", 2.0), d.get("width", 0.5), d.get("height", 0.8)
    frame = [_box("frame", (0, 0, (h - 0.05) / 2), (length / 2, w / 2 + 0.03, (h - 0.05) / 2))]
    # The belt is a slab on a slide joint along x driven by a velocity actuator: objects on it are carried by friction.
    belt = {"name": "belt", "pos": (0, 0, h - 0.025), "joint": {"type": "slide", "axis": (1, 0, 0), "range": (-length / 2, length / 2)},
            "geoms": [_box("belt", (0, 0, 0), (length / 2, w / 2, 0.025))], "actuator": "velocity"}
    return {"geoms": frame, "parts": [belt], "supports": [{"name": "belt", "center": (0, 0), "half": (length / 2, w / 2), "z": h}],
            "footprint": (length / 2, w / 2 + 0.03)}


def _rack(d: Mapping[str, float]) -> dict[str, Any]:
    out = _shelf({"width": d.get("width", 2.7), "depth": d.get("depth", 1.1), "height": d.get("height", 3.0), "levels": d.get("levels", 3)})
    out["geoms"] = [g for g in out["geoms"] if g["name"] != "back"]
    return out


def _guard(d: Mapping[str, float]) -> dict[str, Any]:
    length, h = d.get("length", 2.0), d.get("height", 1.8)
    return {"geoms": [_box("panel", (0, 0, h / 2), (length / 2, 0.015, h / 2))], "parts": [], "supports": [],
            "footprint": (length / 2, 0.03)}


def _cabinet(d: Mapping[str, float]) -> dict[str, Any]:
    w, dep, h, t = d.get("width", 0.6), d.get("depth", 0.5), d.get("height", 0.9), 0.02
    geoms = [_box("side_l", (-w / 2, 0, h / 2), (t / 2, dep / 2, h / 2)), _box("side_r", (w / 2, 0, h / 2), (t / 2, dep / 2, h / 2)),
             _box("back", (0, dep / 2, h / 2), (w / 2, t / 2, h / 2)), _box("bottom", (0, 0, t / 2), (w / 2, dep / 2, t / 2)),
             _box("top", (0, 0, h - t / 2), (w / 2, dep / 2, t / 2))]
    door = {"name": "door", "pos": (-w / 2, -dep / 2, h / 2), "joint": {"type": "hinge", "axis": (0, 0, 1), "range": (-1.75, 0.0)},
            "geoms": [_box("door", (w / 2, -t / 2, 0), (w / 2, t / 2, h / 2 - t)), _box("handle", (w - 0.05, -0.04, 0), (0.01, 0.02, 0.06))]}
    return {"geoms": geoms, "parts": [door], "footprint": (w / 2, dep / 2),
            "supports": [{"name": "inside", "center": (0, 0), "half": (w / 2 - t, dep / 2 - t), "z": t},
                         {"name": "top", "center": (0, 0), "half": (w / 2, dep / 2), "z": h}]}


def _drawers(d: Mapping[str, float]) -> dict[str, Any]:
    w, dep, h, n, t = d.get("width", 0.5), d.get("depth", 0.5), d.get("height", 0.7), int(d.get("drawers", 3)), 0.02
    geoms = [_box("side_l", (-w / 2, 0, h / 2), (t / 2, dep / 2, h / 2)), _box("side_r", (w / 2, 0, h / 2), (t / 2, dep / 2, h / 2)),
             _box("back", (0, dep / 2, h / 2), (w / 2, t / 2, h / 2)), _box("top", (0, 0, h - t / 2), (w / 2, dep / 2, t / 2))]
    step, parts = (h - t) / n, []
    for i in range(n):
        z = i * step + step / 2
        parts.append({"name": f"drawer{i}", "pos": (0, 0, z), "joint": {"type": "slide", "axis": (0, -1, 0), "range": (0.0, 0.8 * dep)},
                      "geoms": [_box("front", (0, -dep / 2, 0), (w / 2 - t, t / 2, step / 2 - 0.005)),
                                _box("tray", (0, 0, -step / 2 + 0.01), (w / 2 - t, dep / 2 - t, 0.005)),
                                _box("handle", (0, -dep / 2 - 0.03, 0), (0.06, 0.01, 0.01))]})
    return {"geoms": geoms, "parts": parts, "footprint": (w / 2, dep / 2),
            "supports": [{"name": "top", "center": (0, 0), "half": (w / 2, dep / 2), "z": h}]}


def _door(d: Mapping[str, float]) -> dict[str, Any]:
    w, h = d.get("width", 0.9), d.get("height", 2.0)
    geoms = [_box("jamb_l", (-w / 2 - 0.05, 0, h / 2), (0.05, 0.07, h / 2)), _box("jamb_r", (w / 2 + 0.05, 0, h / 2), (0.05, 0.07, h / 2)),
             _box("head", (0, 0, h + 0.05), (w / 2 + 0.1, 0.07, 0.05))]
    leaf = {"name": "leaf", "pos": (-w / 2, 0, h / 2), "joint": {"type": "hinge", "axis": (0, 0, 1), "range": (-1.6, 1.6)},
            "geoms": [_box("leaf", (w / 2, 0, 0), (w / 2 - 0.005, 0.02, h / 2 - 0.005)), _box("handle", (w - 0.08, -0.06, 0), (0.06, 0.01, 0.01))]}
    return {"geoms": geoms, "parts": [leaf], "supports": [], "footprint": (w / 2 + 0.1, 0.07)}


def _lidded(d: Mapping[str, float]) -> dict[str, Any]:
    out = _bin({"width": d.get("width", 0.4), "depth": d.get("depth", 0.3), "height": d.get("height", 0.25)})
    w, dep, h = d.get("width", 0.4), d.get("depth", 0.3), d.get("height", 0.25)
    out["parts"] = [{"name": "lid", "pos": (0, dep / 2, h), "joint": {"type": "hinge", "axis": (1, 0, 0), "range": (0.0, 1.9)},
                     "geoms": [_box("lid", (0, -dep / 2, 0.005), (w / 2, dep / 2, 0.005))]}]
    return out


def _pallet(d: Mapping[str, float]) -> dict[str, Any]:
    w, dep, h = d.get("width", 1.2), d.get("depth", 0.8), 0.144
    return {"geoms": [_box("deck", (0, 0, h - 0.011), (w / 2, dep / 2, 0.011)),
                      *[_box(f"block{i}", (x, 0, (h - 0.022) / 2), (0.05, dep / 2, (h - 0.022) / 2)) for i, x in enumerate((-w / 2 + 0.05, 0, w / 2 - 0.05))]],
            "parts": [], "supports": [{"name": "deck", "center": (0, 0), "half": (w / 2, dep / 2), "z": h}], "footprint": (w / 2, dep / 2)}


def _terrain(d: Mapping[str, float]) -> dict[str, Any]:
    """Ground for legged and wheeled robots as a MuJoCo height field: ``pattern`` 0 rough (smoothed value noise of
    ``height`` metres), 1 steps (random flat blocks), 2 slope (a ramp of ``height`` over the length), 3 stairs (``height``
    split into ``steps`` risers). ``seed`` fixes the noise."""
    length, w, height = d.get("length", 4.0), d.get("width", 4.0), d.get("height", 0.08)
    n, pattern, rng = int(d.get("cells", 64)), int(d.get("pattern", 0)), random.Random(int(d.get("seed", 0)))
    if not 8 <= n <= 256 or pattern not in (0, 1, 2, 3):
        raise Refusal("terrain: cells is 8 to 256 and pattern is 0 rough, 1 steps, 2 slope or 3 stairs")
    if pattern == 0:
        coarse = [[rng.random() for _ in range(9)] for _ in range(9)]
        def at(i: int, j: int) -> float:
            x, y = i / (n - 1) * 8, j / (n - 1) * 8
            i0, j0 = min(int(x), 7), min(int(y), 7)
            fx, fy = x - i0, y - j0
            fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
            top = coarse[i0][j0] * (1 - fx) + coarse[i0 + 1][j0] * fx
            low = coarse[i0][j0 + 1] * (1 - fx) + coarse[i0 + 1][j0 + 1] * fx
            return top * (1 - fy) + low * fy
    elif pattern == 1:
        blocks = [[rng.choice((0.0, 0.33, 0.66, 1.0)) for _ in range(8)] for _ in range(8)]
        def at(i: int, j: int) -> float:
            return blocks[min(i * 8 // n, 7)][min(j * 8 // n, 7)]
    elif pattern == 2:
        def at(i: int, j: int) -> float:
            return j / (n - 1)
    else:
        steps = max(1, int(d.get("steps", 8)))
        def at(i: int, j: int) -> float:
            return min(steps - 1, j * steps // n) / max(steps - 1, 1)
    # MJCF height fields are stored row by row from -y to +y; values are normalised to 0..1 and scaled by size's third.
    elevation = [round(at(i, j), 4) for j in range(n) for i in range(n)]
    field = {"nrow": n, "ncol": n, "size": (length / 2, w / 2, max(height, 1e-4), 0.05), "elevation": elevation}
    return {"geoms": [{"name": "ground", "type": "hfield", "pos": (0, 0, 0), "half": (length / 2, w / 2, height)}],
            "parts": [], "supports": [], "footprint": (length / 2, w / 2), "hfield": field}


#: The fixture library: kind -> builder from the fixture's own sizes (metres), each with defaults.
FIXTURES = {"table": _table, "shelf": _shelf, "bin": _bin, "conveyor": _conveyor, "pallet_rack": _rack, "guard": _guard,
            "cabinet": _cabinet, "drawer_unit": _drawers, "door": _door, "lidded_box": _lidded, "pallet": _pallet,
            "terrain": _terrain}
SHAPES = ("box", "cylinder", "sphere")


def _f(v: float) -> str:
    return f"{v:.5g}"


def _v(vs) -> str:
    return " ".join(_f(v) for v in vs)


def _rot(x: float, y: float, yaw: float) -> tuple[float, float]:
    c, s = math.cos(yaw), math.sin(yaw)
    return c * x - s * y, s * x + c * y


def _corners(cx: float, cy: float, hx: float, hy: float, yaw: float) -> list[tuple[float, float]]:
    return [(cx + p, cy + q) for p, q in (_rot(sx * hx, sy * hy, yaw) for sx, sy in ((1, 1), (1, -1), (-1, -1), (-1, 1)))]


def _overlap(a: list, b: list) -> bool:
    """Separating axis test of two convex quadrilaterals given by their corners."""
    for poly in (a, b):
        for i in range(4):
            (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % 4]
            nx, ny = y2 - y1, x1 - x2
            pa, pb = [nx * x + ny * y for x, y in a], [nx * x + ny * y for x, y in b]
            if max(pa) <= min(pb) + 1e-9 or max(pb) <= min(pa) + 1e-9:
                return False
    return True


def _footprint(obj: Mapping[str, Any]) -> tuple[float, float]:
    size = obj["size"]
    if obj["shape"] == "box":
        return size[0], size[1]
    return size[0], size[0]


def _height(obj: Mapping[str, Any]) -> float:
    size = obj["size"]
    return size[2] if obj["shape"] == "box" else size[1] if obj["shape"] == "cylinder" else size[0]


def _read(params: Mapping[str, Any]) -> dict[str, Any]:
    try:
        scene = json.loads(Path(str(params["scene"])).read_text())
    except (OSError, ValueError) as error:
        raise Refusal(f"params.scene is not a readable JSON file: {error}") from None
    if not isinstance(scene, dict) or not isinstance(scene.get("fixtures", []), list):
        raise Refusal("the scene file is an object with a fixtures list")
    return scene


def _objects(scene: Mapping[str, Any], fixtures: Mapping[str, Any]) -> list[dict[str, Any]]:
    out = []
    for obj in scene.get("objects", []):
        shape, size = obj.get("shape"), obj.get("size")
        if shape not in SHAPES:
            raise Refusal(f"object {obj.get('name')!r}: shape is one of {', '.join(SHAPES)}")
        need = 3 if shape == "box" else 2 if shape == "cylinder" else 1
        if not isinstance(size, list) or len(size) != need or not all(isinstance(s, (int, float)) and 0 < s <= 2 for s in size):
            raise Refusal(f"object {obj.get('name')!r}: a {shape} has {need} half-sizes in metres, each over 0 and at most 2")
        on = obj.get("on", "floor")
        if on != "floor" and on.split(".")[0] not in fixtures:
            raise Refusal(f"object {obj.get('name')!r} stands on {on!r}, which no fixture is")
        for i in range(int(obj.get("count", 1))):
            out.append({**obj, "name": f"{obj['name']}_{i}" if obj.get("count", 1) > 1 else obj["name"], "on": on})
    if len(out) > OBJECTS_MAX:
        raise Refusal(f"the scene has {len(out)} loose objects; at most {OBJECTS_MAX}")
    names = [o["name"] for o in out] + list(fixtures)
    if len(set(names)) != len(names):
        raise Refusal("every fixture and object has its own name")
    return out


def _surfaces(fixture: Mapping[str, Any]) -> list[dict[str, Any]]:
    cx, cy, yaw = fixture["x"], fixture["y"], fixture["yaw"]
    out = []
    for s in fixture["built"]["supports"]:
        ox, oy = _rot(*s["center"], yaw)
        out.append({"fixture": fixture["name"], "name": s["name"], "x": cx + ox, "y": cy + oy, "hx": s["half"][0],
                    "hy": s["half"][1], "z": s["z"], "yaw": yaw})
    return out


def _sample(rng: random.Random, objects: list, surfaces: Mapping[str, list], floor: tuple, clearance: float):
    """One reset: a pose for every object, or None when some object found no free place in TRIES draws."""
    placed: list[tuple[str, list]] = []
    poses = {}
    for obj in objects:
        on = obj["on"]
        if on == "floor":
            choices = [{"fixture": "floor", "name": "floor", "x": 0.0, "y": 0.0, "hx": floor[0], "hy": floor[1], "z": 0.0, "yaw": 0.0}]
        else:
            fixture, _, surface = on.partition(".")
            choices = [s for s in surfaces[fixture] if not surface or s["name"] == surface]
        fx, fy = _footprint(obj)
        for _ in range(TRIES):
            s = rng.choice(choices)
            room_x, room_y = s["hx"] - fx - clearance, s["hy"] - fy - clearance
            if room_x < 0 or room_y < 0:
                break
            lx, ly = rng.uniform(-room_x, room_x), rng.uniform(-room_y, room_y)
            ox, oy = _rot(lx, ly, s["yaw"])
            x, y, yaw = s["x"] + ox, s["y"] + oy, rng.uniform(-math.pi, math.pi) if obj["shape"] != "sphere" else 0.0
            quad = _corners(x, y, fx + clearance / 2, fy + clearance / 2, yaw)
            key = f"{s['fixture']}.{s['name']}"
            if any(k == key and _overlap(quad, q) for k, q in placed):
                continue
            placed.append((key, quad))
            poses[obj["name"]] = {"pos": [round(x, 5), round(y, 5), round(s["z"] + _height(obj) + 0.001, 5)],
                                  "yaw": round(yaw, 5), "on": key}
            break
        else:
            return None
        if obj["name"] not in poses:
            return None
    return poses


def _quat(yaw: float) -> list[float]:
    return [round(math.cos(yaw / 2), 6), 0.0, 0.0, round(math.sin(yaw / 2), 6)]


def _xyaxes(pos, at) -> str:
    fwd = [a - p for a, p in zip(at, pos)]
    n = math.sqrt(sum(v * v for v in fwd)) or 1.0
    fwd = [v / n for v in fwd]
    right = [fwd[1], -fwd[0], 0.0]
    rn = math.sqrt(sum(v * v for v in right))
    if rn < 1e-6:
        right = [1.0, 0.0, 0.0]
    else:
        right = [v / rn for v in right]
    up = [right[1] * fwd[2] - right[2] * fwd[1], right[2] * fwd[0] - right[0] * fwd[2], right[0] * fwd[1] - right[1] * fwd[0]]
    return _v(right + up)


def _geom_xml(prefix: str, g: Mapping[str, Any], rgba: str) -> str:
    if g.get("type") == "hfield":
        return f'<geom name="{prefix}_{g["name"]}" type="hfield" hfield="{prefix}_field" pos="{_v(g["pos"])}" rgba="0.5 0.55 0.45 1"/>'
    return f'<geom name="{prefix}_{g["name"]}" type="box" pos="{_v(g["pos"])}" size="{_v(g["half"])}" rgba="{rgba}"/>'


def _mjcf(scene: Mapping[str, Any], fixtures: list, objects: list, first: Mapping[str, Any], resets: list, cameras: list,
          floor: tuple) -> tuple[str, list[str]]:
    lines = ['<mujoco model="{}">'.format(str(scene.get("name", "scene")).replace('"', "")),
             '  <option timestep="0.002" gravity="0 0 -9.81"/>', '  <compiler angle="radian"/>', "  <worldbody>",
             '    <light pos="0 0 4" dir="0 0 -1" directional="true"/>',
             f'    <geom name="floor" type="plane" size="{_f(floor[0])} {_f(floor[1])} 0.1" rgba="0.8 0.8 0.8 1"/>']
    robot = scene.get("robot")
    joints, actuators = [], []
    for fx in fixtures:
        lines.append(f'    <body name="{fx["name"]}" pos="{_f(fx["x"])} {_f(fx["y"])} 0" euler="0 0 {_f(fx["yaw"])}">')
        lines += ["      " + _geom_xml(fx["name"], g, "0.6 0.5 0.4 1") for g in fx["built"]["geoms"]]
        for part in fx["built"]["parts"]:
            j = part["joint"]
            jname = f'{fx["name"]}_{part["name"]}_joint'
            joints.append({"name": jname, "fixture": fx["name"], "type": j["type"], "range": list(j["range"])})
            lines.append(f'      <body name="{fx["name"]}_{part["name"]}" pos="{_v(part["pos"])}">')
            lines.append(f'        <joint name="{jname}" type="{j["type"]}" axis="{_v(j["axis"])}" range="{_v(j["range"])}" '
                         f'limited="true" damping="{"50" if part.get("actuator") else "0.5"}"/>')
            lines += ["        " + _geom_xml(f'{fx["name"]}_{part["name"]}', g, "0.45 0.45 0.5 1") for g in part["geoms"]]
            lines.append("      </body>")
            if part.get("actuator") == "velocity":
                actuators.append(f'    <velocity name="{jname}_drive" joint="{jname}" kv="200"/>')
        lines.append("    </body>")
    for obj in objects:
        pose = first[obj["name"]]
        size = _v(obj["size"])
        mass = float(obj.get("mass", 0.1))
        lines.append(f'    <body name="{obj["name"]}" pos="{_v(pose["pos"])}" quat="{_v(_quat(pose["yaw"]))}">')
        lines.append(f'      <freejoint name="{obj["name"]}_free"/>')
        lines.append(f'      <geom name="{obj["name"]}" type="{obj["shape"]}" size="{size}" mass="{_f(mass)}" rgba="0.2 0.5 0.8 1"/>')
        lines.append("    </body>")
    for cam in cameras:
        lines.append(f'    <camera name="{cam["name"]}" pos="{_v(cam["pos"])}" xyaxes="{_xyaxes(cam["pos"], cam["look_at"])}" '
                     f'fovy="{_f(cam.get("fovy", 45))}"/>')
    lines.append("  </worldbody>")
    fields = [f for f in fixtures if "hfield" in f["built"]]
    if fields:
        at = lines.index("  <worldbody>")
        lines[at:at] = ["  <asset>"] + [f'    <hfield name="{f["name"]}_field" nrow="{f["built"]["hfield"]["nrow"]}" '
                                        f'ncol="{f["built"]["hfield"]["ncol"]}" size="{_v(f["built"]["hfield"]["size"])}" '
                                        f'elevation="{_v(f["built"]["hfield"]["elevation"])}"/>' for f in fields] + ["  </asset>"]
    if robot:
        lines.insert(lines.index("  <worldbody>"), f'  <include file="{robot["file"]}"/>')
    if actuators:
        lines += ["  <actuator>", *actuators, "  </actuator>"]
    notes = []
    if robot:
        notes.append("a robot file is included, so the resets are not written as keyframes (its joints' order is the robot's)")
    elif resets:
        lines.append("  <keyframe>")
        for i, reset in enumerate(resets[:100]):
            qpos = [0.0] * len(joints)
            for obj in objects:
                p = reset[obj["name"]]
                qpos += p["pos"] + _quat(p["yaw"])
            lines.append(f'    <key name="reset{i}" qpos="{_v(qpos)}"/>')
        lines.append("  </keyframe>")
        if len(resets) > 100:
            notes.append("the first 100 resets are keyframes; every reset is in resets.json")
    lines.append("</mujoco>")
    return "\n".join(lines) + "\n", notes, joints


def compose(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    unknown = set(params) - {"scene", "seed", "resets", "clearance"}
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    scene = _read(params)
    resets_n = int(params.get("resets", 20))
    clearance = float(params.get("clearance", 0.01))
    if not 1 <= resets_n <= RESETS_MAX:
        raise Refusal(f"params.resets is 1 to {RESETS_MAX}")
    raw = scene.get("fixtures", [])
    if len(raw) > FIXTURES_MAX:
        raise Refusal(f"the scene has {len(raw)} fixtures; at most {FIXTURES_MAX}")
    fixtures, by_name = [], {}
    for f in raw:
        kind, name = f.get("kind"), f.get("name")
        if kind not in FIXTURES:
            raise Refusal(f"fixture {name!r}: kind is one of {', '.join(sorted(FIXTURES))}")
        if not isinstance(name, str) or not name.replace("_", "").isalnum() or name in by_name:
            raise Refusal("every fixture has its own name of letters, digits and underscores")
        pos = f.get("pos", [0, 0])
        built = FIXTURES[kind]({k: float(v) for k, v in (f.get("size") or {}).items()})
        fx = {"name": name, "kind": kind, "x": float(pos[0]), "y": float(pos[1]), "yaw": math.radians(float(f.get("yaw", 0))),
              "built": built}
        fixtures.append(fx)
        by_name[name] = fx
    for i, a in enumerate(fixtures):
        qa = _corners(a["x"], a["y"], *a["built"]["footprint"], a["yaw"])
        for b in fixtures[i + 1:]:
            if _overlap(qa, _corners(b["x"], b["y"], *b["built"]["footprint"], b["yaw"])):
                raise Refusal(f"fixtures {a['name']} and {b['name']} overlap on the floor")
    for cam in scene.get("cameras", []):
        if not (isinstance(cam.get("name"), str) and len(cam.get("pos", [])) == 3 and len(cam.get("look_at", [])) == 3):
            raise Refusal("every camera has a name, a pos and a look_at, each of three numbers")
    objects = _objects(scene, by_name)
    surfaces = {fx["name"]: _surfaces(fx) for fx in fixtures}
    for obj in objects:
        if obj["on"] != "floor":
            fixture, _, surface = obj["on"].partition(".")
            if not [s for s in surfaces[fixture] if not surface or s["name"] == surface]:
                raise Refusal(f"object {obj['name']} stands on {obj['on']}, which has no support surface "
                              f"({', '.join(s['name'] for s in surfaces[fixture]) or 'none'})")
    floor = tuple(float(v) for v in scene.get("floor", [3.0, 3.0]))
    rng = random.Random(int(params.get("seed", 0)))
    resets, missed = [], 0
    for _ in range(resets_n):
        poses = _sample(rng, objects, surfaces, floor, clearance)
        if poses is None:
            missed += 1
        else:
            resets.append(poses)
    if objects and not resets:
        raise Failure(f"no reset of {resets_n} placed every object without overlap: the surfaces are too small for them")
    first = resets[0] if resets else {}
    xml, notes, joints = _mjcf(scene, fixtures, objects, first, resets, scene.get("cameras", []), floor)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "scene.xml").write_text(xml)
    (OUT / "resets.json").write_text(json.dumps({"seed": int(params.get("seed", 0)), "clearance": clearance,
                                                 "resets": resets}, indent=1) + "\n")
    report = {"op": "physics.compose", "fixtures": [{"name": f["name"], "kind": f["kind"], "pos": [f["x"], f["y"]],
                                                   "yaw": round(f["yaw"], 5), "surfaces": surfaces[f["name"]]} for f in fixtures],
              "joints": joints, "objects": len(objects), "cameras": [c["name"] for c in scene.get("cameras", [])],
              "robot": (scene.get("robot") or {}).get("file"), "resets_asked": resets_n, "resets_valid": len(resets),
              "valid_share": round(len(resets) / resets_n, 4), "library": sorted(FIXTURES), "notes": notes,
              "next": "physics.run settles the scene (kinetic energy and penetration); physics.control proves the success test"}
    (OUT / "scene.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"fixtures": len(fixtures), "joints": len(joints), "objects": len(objects), "resets_valid": len(resets),
            "valid_share": report["valid_share"]}
