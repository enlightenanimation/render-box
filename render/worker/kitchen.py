"""The kitchen part of ``physics.compose``'s fixture library, our own geometry in primitive shapes: appliances whose
doors, racks, drawers, knobs and lever move on limited joints, and hollow kitchenware (mug, bowl, plate, pan, cutlery)
made of a few boxes each, so a thing can be put inside it. Every fixture's front faces -y, as the cabinet's does.

A builder returns what ``scene_compose.py``'s own builders return, and also: ``regions`` (named boxes, written as MuJoCo
sites, that ``task.check`` and an environment package's ``in`` atom read; one with ``part`` rides on that part), a
``clear`` height on each support surface that has a ceiling, and ``quiet`` (a part never touches its own fixture's
frame: the joint limits are the stops). Sizes are metres; a moving part's servo gains follow from its own inertia.
Standard library only."""
from __future__ import annotations

import math
from typing import Any, Mapping

T = 0.02                                  # the panels' thickness
GAP = 0.004                               # the slit round a door or a drawer front
WOOD, STEEL, WHITE, DARK, GLASS = ("0.72 0.58 0.42 1", "0.72 0.74 0.76 1", "0.92 0.92 0.9 1", "0.15 0.15 0.17 1",
                                   "0.25 0.3 0.35 0.6")
DOOR_OPEN = 1.92                          # 110 degrees
#: A door or drawer counts its density as a hollow panel's, not a solid block's (kg/m3).
PANEL_DENSITY = 350.0


class BadSize(ValueError):
    """A size override that leaves no fixture."""


def _box(name: str, center, half, rgba: str = "", **more: Any) -> dict[str, Any]:
    if min(half) <= 0:
        raise BadSize(f"its {name} would have no thickness: give larger sizes")
    return {"name": name, "pos": tuple(center), "half": tuple(half), **({"rgba": rgba} if rgba else {}), **more}


def _cyl(name: str, center, radius: float, half: float, axis=(0, 0, 1), rgba: str = "", **more: Any) -> dict[str, Any]:
    if radius <= 0 or half <= 0:
        raise BadSize(f"its {name} would have no thickness: give larger sizes")
    return {"name": name, "type": "cylinder", "pos": tuple(center), "half": (radius, half), "zaxis": tuple(axis),
            **({"rgba": rgba} if rgba else {}), **more}


def _shell(w: float, dep: float, z0: float, z1: float, rgba: str, *, bottom: bool = True, top: bool = True) -> list[dict[str, Any]]:
    """A box open at the front, its outer sides at ``w`` and ``dep`` and its panels ``T`` thick."""
    mid, half = (z0 + z1) / 2, (z1 - z0) / 2
    out = [_box("side_l", (-w / 2 + T / 2, 0, mid), (T / 2, dep / 2, half), rgba),
           _box("side_r", (w / 2 - T / 2, 0, mid), (T / 2, dep / 2, half), rgba),
           _box("back", (0, dep / 2 - T / 2, mid), (w / 2 - T, T / 2, half), rgba)]
    if bottom:
        out.append(_box("bottom", (0, -T / 2, z0 + T / 2), (w / 2 - T, dep / 2 - T / 2, T / 2), rgba))
    if top:
        out.append(_box("top", (0, -T / 2, z1 - T / 2), (w / 2 - T, dep / 2 - T / 2, T / 2), rgba))
    return out


def _side_door(name: str, w: float, dep: float, z0: float, z1: float, rgba: str) -> dict[str, Any]:
    """A door hinged on the left edge (its joint opens it toward the front, 0 closed)."""
    half = (z1 - z0) / 2 - GAP
    return {"name": name, "pos": (-w / 2, -dep / 2 - GAP, (z0 + z1) / 2),
            "joint": {"type": "hinge", "axis": (0, 0, -1), "range": (0.0, DOOR_OPEN)},
            "geoms": [_box("panel", (w / 2, -T / 2, 0), (w / 2 - GAP, T / 2, half), rgba, density=PANEL_DENSITY),
                      _box("handle", (w - 0.05, -T - 0.02, 0), (0.01, 0.02, min(0.12, half * 0.6)), STEEL, density=PANEL_DENSITY)]}


def _drop_door(name: str, w: float, dep: float, z0: float, z1: float, rgba: str) -> dict[str, Any]:
    """A door hinged on its bottom edge that opens down to level (its springs carry it, as an oven door's do)."""
    h = z1 - z0
    return {"name": name, "pos": (0, -dep / 2 - GAP, z0), "carried": True,
            "joint": {"type": "hinge", "axis": (1, 0, 0), "range": (0.0, math.pi / 2)},
            "geoms": [_box("panel", (0, -T / 2, h / 2), (w / 2 - GAP, T / 2, h / 2 - GAP), rgba, density=PANEL_DENSITY),
                      _box("handle", (0, -T - 0.025, h - 0.05), (w / 2 - 0.08, 0.01, 0.01), STEEL, density=PANEL_DENSITY)]}


def _tray(name: str, w: float, dep: float, z: float, wall: float, travel: float, rgba: str, front: float = 0.0) -> dict[str, Any]:
    """A drawer or a rack: a floor with four low walls on a slide toward the front; ``front`` is a front panel's
    height above and below the tray's middle (0: none)."""
    hx, hy, t = w / 2, dep / 2, 0.004
    geoms = [_box("floor", (0, 0, -wall / 2 + t), (hx, hy, t), rgba, density=PANEL_DENSITY),
             _box("wall_n", (0, hy - t, 0), (hx, t, wall / 2), rgba, density=PANEL_DENSITY),
             _box("wall_s", (0, -hy + t, 0), (hx, t, wall / 2), rgba, density=PANEL_DENSITY),
             _box("wall_e", (hx - t, 0, 0), (t, hy, wall / 2), rgba, density=PANEL_DENSITY),
             _box("wall_w", (-hx + t, 0, 0), (t, hy, wall / 2), rgba, density=PANEL_DENSITY)]
    if front:
        geoms += [_box("front", (0, -hy - T / 2 - GAP, 0), (hx + T, T / 2, front), rgba, density=PANEL_DENSITY),
                  _box("handle", (0, -hy - T - GAP - 0.02, 0), (min(0.08, hx / 2), 0.02, 0.008), STEEL, density=PANEL_DENSITY)]
    return {"name": name, "pos": (0, 0, z), "joint": {"type": "slide", "axis": (0, -1, 0), "range": (0.0, travel)}, "geoms": geoms}


def _tray_region(part: str, w: float, dep: float, wall: float) -> dict[str, Any]:
    return {"name": part, "part": part, "center": (0, 0, 0.03), "half": (w / 2 - 0.008, dep / 2 - 0.008, wall / 2 + 0.03)}


def _counter(d: Mapping[str, float]) -> dict[str, Any]:
    w, dep, h = d.get("width", 1.2), d.get("depth", 0.6), d.get("height", 0.9)
    return {"geoms": [_box("body", (0, 0.01, (h - 0.04) / 2), (w / 2, dep / 2 - 0.01, (h - 0.04) / 2), WOOD),
                      _box("top", (0, 0, h - 0.02), (w / 2, dep / 2, 0.02), STEEL)],
            "parts": [], "supports": [{"name": "top", "center": (0, 0), "half": (w / 2, dep / 2), "z": h}],
            "footprint": (w / 2, dep / 2), "height": h}


def _sink(d: Mapping[str, float]) -> dict[str, Any]:
    w, dep, h = d.get("width", 0.9), d.get("depth", 0.6), d.get("height", 0.9)
    bw, bd, deep = d.get("basin_width", 0.5), d.get("basin_depth", 0.38), d.get("basin_deep", 0.2)
    if bw > w - 0.1 or bd > dep - 0.16 or deep > h - 0.1:
        raise BadSize("the basin leaves no rim: basin_width is at most width - 0.1, basin_depth depth - 0.16, basin_deep height - 0.1")
    by = -(dep - bd) / 2 + 0.05                                # the basin sits forward, the tap behind it
    south, north = (by - bd / 2 + dep / 2) / 2, (dep / 2 - by - bd / 2) / 2
    side, low, t = (w - bw) / 4, h - deep, 0.01
    mid = (low + h) / 2
    geoms = [_box("body", (0, 0.01, (low - 2 * t) / 2), (w / 2, dep / 2 - 0.01, (low - 2 * t) / 2), WOOD),
             _box("basin_floor", (0, by, low - t), (bw / 2 + t, bd / 2 + t, t), STEEL),
             _box("rim_s", (0, -dep / 2 + south, mid), (w / 2, south, deep / 2), STEEL),
             _box("rim_n", (0, dep / 2 - north, mid), (w / 2, north, deep / 2), STEEL),
             _box("rim_w", (-w / 2 + side, by, mid), (side, bd / 2, deep / 2), STEEL),
             _box("rim_e", (w / 2 - side, by, mid), (side, bd / 2, deep / 2), STEEL)]
    tap_y = dep / 2 - min(north, 0.05)
    reach = (tap_y - by) / 2
    geoms += [_cyl("tap_post", (0, tap_y, h + 0.12), 0.015, 0.12, rgba=STEEL),
              _box("tap_arm", (0, tap_y - reach, h + 0.25), (0.012, reach, 0.012), STEEL)]
    lever = {"name": "lever", "pos": (0.06, tap_y, h + 0.02),
             "joint": {"type": "hinge", "axis": (0, 0, 1), "range": (0.0, math.pi / 2)},
             "geoms": [_box("lever", (0, -0.03, 0.02), (0.008, 0.04, 0.006), STEEL)]}
    return {"geoms": geoms, "parts": [lever],
            "supports": [{"name": "basin", "center": (0, by), "half": (bw / 2, bd / 2), "z": low},
                         {"name": "left", "center": (-w / 2 + side, by), "half": (side, bd / 2), "z": h},
                         {"name": "right", "center": (w / 2 - side, by), "half": (side, bd / 2), "z": h}],
            "regions": [{"name": "basin", "center": (0, by, mid), "half": (bw / 2, bd / 2, deep / 2)},
                        {"name": "spout", "center": (0, by, h + 0.225), "half": (0.008, 0.008, 0.008)}],
            "footprint": (w / 2, dep / 2), "height": h + 0.262}


def _stove(d: Mapping[str, float]) -> dict[str, Any]:
    w, dep, h = d.get("width", 0.76), d.get("depth", 0.6), d.get("height", 0.9)
    geoms = [_box("body", (0, 0.01, (h - T) / 2), (w / 2, dep / 2 - 0.01, (h - T) / 2), WHITE),
             _box("top", (0, 0, h - T / 2), (w / 2, dep / 2, T / 2), DARK)]
    parts, supports, regions = [], [], []
    r = min(w, dep) * 0.15
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        x, y = sx * w / 4, sy * dep / 4
        geoms.append(_cyl(f"burner{i}", (x, y, h + 0.005), r, 0.005, rgba="0.3 0.3 0.32 1"))
        supports.append({"name": f"burner{i}", "center": (x, y), "half": (r, r), "z": h + 0.01, "hang": True})
        regions.append({"name": f"burner{i}", "center": (x, y, h + 0.06), "half": (r, r, 0.05)})
        parts.append({"name": f"knob{i}", "pos": ((i - 1.5) * w / 5, -dep / 2 + 0.01, h - 0.08),
                      "joint": {"type": "hinge", "axis": (0, -1, 0), "range": (0.0, 1.5 * math.pi)},
                      "geoms": [_cyl("knob", (0, -0.018, 0), 0.02, 0.014, (0, 1, 0), DARK),
                                _box("grip", (0, -0.036, 0), (0.004, 0.006, 0.018), DARK)]})
    return {"geoms": geoms, "parts": parts, "supports": supports, "regions": regions, "footprint": (w / 2, dep / 2),
            "height": h + 0.01}


def _oven(d: Mapping[str, float]) -> dict[str, Any]:
    w, dep, h = d.get("width", 0.6), d.get("depth", 0.6), d.get("height", 0.85)
    base = 0.12                                                # the plinth under the door
    iw, idep = w - 2 * T, dep - T
    z = base + (h - base) * 0.45
    rack = _tray("rack", iw - 0.03, idep - 0.06, z, 0.02, 0.6 * idep, STEEL)
    return {"geoms": [_box("plinth", (0, 0.01, base / 2), (w / 2, dep / 2 - 0.01, base / 2), DARK), *_shell(w, dep, base, h, DARK)],
            "parts": [_drop_door("door", w, dep, base, h, GLASS), rack],
            "supports": [{"name": "rack", "center": (0, 0), "half": ((iw - 0.03) / 2 - 0.008, (idep - 0.06) / 2 - 0.008), "z": z - 0.002,
                          "clear": h - T - z - 0.01},
                         {"name": "top", "center": (0, 0), "half": (w / 2 - T, dep / 2 - T), "z": h}],
            "regions": [{"name": "inside", "center": (0, -T / 2, (base + h) / 2), "half": (iw / 2, idep / 2, (h - base) / 2 - T)}],
            "footprint": (w / 2, dep / 2), "height": h}


def _microwave(d: Mapping[str, float]) -> dict[str, Any]:
    w, dep, h = d.get("width", 0.5), d.get("depth", 0.36), d.get("height", 0.3)
    panel = 0.1                                                # the controls beside the door
    iw = w - panel
    geoms = [_box("controls", (w / 2 - panel / 2, 0, h / 2), (panel / 2, dep / 2, h / 2), DARK),
             *({**g, "pos": (g["pos"][0] - panel / 2, *g["pos"][1:])} for g in _shell(iw, dep, 0, h, WHITE))]
    door = _side_door("door", iw, dep, 0, h, GLASS)
    door["pos"] = (-w / 2, *door["pos"][1:])
    dial = {"name": "dial", "pos": (w / 2 - panel / 2, -dep / 2 - 0.002, h * 0.3),
            "joint": {"type": "hinge", "axis": (0, -1, 0), "range": (0.0, 1.5 * math.pi)},
            "geoms": [_cyl("dial", (0, -0.012, 0), 0.022, 0.01, (0, 1, 0), STEEL)]}
    return {"geoms": geoms, "parts": [door, dial],
            "supports": [{"name": "inside", "center": (-panel / 2, 0), "half": (iw / 2 - T, dep / 2 - T), "z": T, "clear": h - 2 * T},
                         {"name": "top", "center": (0, 0), "half": (w / 2 - T, dep / 2 - T), "z": h}],
            "regions": [{"name": "inside", "center": (-panel / 2, -T / 2, h / 2), "half": (iw / 2 - T, dep / 2 - T / 2, h / 2 - T)}],
            "footprint": (w / 2, dep / 2), "height": h}


def _fridge(d: Mapping[str, float]) -> dict[str, Any]:
    w, dep, h, n = d.get("width", 0.7), d.get("depth", 0.7), d.get("height", 1.8), int(d.get("levels", 4))
    if not 1 <= n <= 8:
        raise BadSize("levels is 1 to 8")
    base = 0.1
    geoms = [_box("plinth", (0, 0.01, base / 2), (w / 2, dep / 2 - 0.01, base / 2), DARK), *_shell(w, dep, base, h, WHITE)]
    supports, step = [], (h - base - 2 * T) / n
    for i in range(n):
        z = base + T + i * step
        if i:                                                  # level0 is the cabinet's own floor
            geoms.append(_box(f"shelf{i}", (0, 0.02, z - 0.005), (w / 2 - T, dep / 2 - T - 0.02, 0.005), GLASS))
        supports.append({"name": f"level{i}", "center": (0, 0.02), "half": (w / 2 - T, dep / 2 - T - 0.02), "z": z, "clear": step - 0.01})
    return {"geoms": geoms, "parts": [_side_door("door", w, dep, base, h, WHITE)], "supports": supports,
            "regions": [{"name": "inside", "center": (0, -T / 2, (base + h) / 2), "half": (w / 2 - T, dep / 2 - T / 2, (h - base) / 2 - T)}],
            "footprint": (w / 2, dep / 2), "height": h}


def _dishwasher(d: Mapping[str, float]) -> dict[str, Any]:
    w, dep, h = d.get("width", 0.6), d.get("depth", 0.6), d.get("height", 0.85)
    base, rw, rd = 0.1, w - 2 * T - 0.03, dep - T - 0.06
    z, parts, supports = base + T + 0.08, [_drop_door("door", w, dep, base, h, STEEL)], []
    upper = base + (h - base) * 0.55
    for name, at, wall in (("lower_rack", z, 0.1), ("upper_rack", upper, 0.08)):
        rack = _tray(name, rw, rd, at, wall, 0.8 * rd, STEEL)
        for i in range(-3, 4):                                 # the tines plates lean on, in the rack's back half
            rack["geoms"].append(_box(f"tine{i + 3}", (i * rw / 8, rd / 4, -wall / 2 + 0.034), (0.002, rd / 5, 0.026), STEEL, density=PANEL_DENSITY))
        parts.append(rack)
        supports.append({"name": name, "center": (0, -rd / 4 + 0.004), "half": (rw / 2 - 0.01, rd / 4 - 0.012), "z": at - wall / 2 + 0.008,
                         "clear": (upper - 0.04 if name == "lower_rack" else h - T) - (at - wall / 2) - 0.02})
    return {"geoms": [_box("plinth", (0, 0.01, base / 2), (w / 2, dep / 2 - 0.01, base / 2), DARK), *_shell(w, dep, base, h, STEEL)],
            "parts": parts, "supports": supports,
            "regions": [{"name": "inside", "center": (0, -T / 2, (base + h) / 2), "half": (w / 2 - T, dep / 2 - T / 2, (h - base) / 2 - T)},
                        _tray_region("lower_rack", rw, rd, 0.1), _tray_region("upper_rack", rw, rd, 0.08)],
            "footprint": (w / 2, dep / 2), "height": h}


def _kitchen_drawers(d: Mapping[str, float]) -> dict[str, Any]:
    w, dep, h, n = d.get("width", 0.5), d.get("depth", 0.6), d.get("height", 0.9), int(d.get("drawers", 3))
    if not 1 <= n <= 6:
        raise BadSize("drawers is 1 to 6")
    top, base = 0.04, 0.08
    step, tw, td = (h - top - base) / n, w - 2 * T - 0.02, dep - T - 0.03
    wall = min(step * 0.6, 0.12)
    geoms = [*_shell(w, dep, 0, h - top, WOOD, top=False), _box("plinth", (0, 0.01, (T + base - 0.01) / 2), (w / 2 - T, dep / 2 - 0.03, (base - 0.01 - T) / 2), WOOD),
             _box("top", (0, 0, h - top / 2), (w / 2, dep / 2, top / 2), STEEL)]
    parts, supports, regions = [], [{"name": "top", "center": (0, 0), "half": (w / 2, dep / 2), "z": h}], []
    for i in range(n):
        z = base + step * (i + 0.5)
        name = f"drawer{i}"
        # the front hangs before the frame, so the tray sits a little behind the fixture's front face
        parts.append(_tray(name, tw, td, z, wall, min(0.5, 0.85 * td), WOOD, front=step / 2 - GAP))
        parts[-1]["pos"] = (0, -(dep - td) / 2 + GAP, z)
        supports.append({"name": name, "center": (0, -(dep - td) / 2 + GAP), "half": (tw / 2 - 0.01, td / 2 - 0.01),
                         "z": z - wall / 2 + 0.008, "clear": step / 2 + wall / 2 - 0.03})
        regions.append(_tray_region(name, tw, td, wall))
    return {"geoms": geoms, "parts": parts, "supports": supports, "regions": regions, "footprint": (w / 2, dep / 2), "height": h}


def _wall_cabinet(d: Mapping[str, float]) -> dict[str, Any]:
    w, dep, h, low = d.get("width", 0.6), d.get("depth", 0.33), d.get("height", 0.7), d.get("bottom", 1.4)
    shelf = low + h / 2
    room = h / 2 - 2 * T
    return {"geoms": [*_shell(w, dep, low, low + h, WOOD), _box("shelf", (0, 0, shelf), (w / 2 - T, dep / 2 - T, T / 2), WOOD)],
            "parts": [_side_door("door", w, dep, low, low + h, WOOD)],
            "supports": [{"name": "lower", "center": (0, 0), "half": (w / 2 - T, dep / 2 - T), "z": low + T, "clear": room},
                         {"name": "upper", "center": (0, 0), "half": (w / 2 - T, dep / 2 - T), "z": shelf + T / 2, "clear": room}],
            "regions": [{"name": "inside", "center": (0, -T / 2, low + h / 2), "half": (w / 2 - T, dep / 2 - T / 2, h / 2 - T)}],
            "footprint": (w / 2, dep / 2), "base": low, "height": low + h}


#: The kitchen's kinds. ``quiet`` is set on each: a moving part and its own fixture's frame do not collide.
KITCHEN = {kind: (lambda d, build=build: {**build(d), "quiet": True}) for kind, build in {
    "counter": _counter, "sink": _sink, "stove": _stove, "oven": _oven, "microwave": _microwave, "fridge": _fridge,
    "dishwasher": _dishwasher, "kitchen_drawers": _kitchen_drawers, "wall_cabinet": _wall_cabinet}.items()}


# -- kitchenware ---------------------------------------------------------------------------------------------------

def _ring(radius: float, half: float, wall: float, z: float, sides: int = 12) -> list[dict[str, Any]]:
    """A round wall of ``sides`` flat staves whose inner faces touch a circle of ``radius``."""
    middle = radius + wall / 2
    long = (radius + wall) * math.tan(math.pi / sides)
    return [_box(f"wall{i}", (middle * math.cos(a), middle * math.sin(a), z), (wall / 2, long, half), yaw=a)
            for i, a in enumerate(2 * math.pi * k / sides for k in range(sides))]


def _cup(radius: float, tall: float, wall: float, handle: float = 0.0) -> dict[str, Any]:
    """An open round vessel, its origin at half its height; the hollow is its region ``inside``."""
    floor = wall
    geoms = [_cyl("floor", (0, 0, -tall / 2 + floor / 2), radius + wall / 2, floor / 2), *_ring(radius, tall / 2, wall, 0)]
    if handle:
        geoms.append(_box("handle", (radius + wall + handle / 2, 0, 0), (handle / 2, 0.006, tall * 0.3)))
    return {"geoms": geoms, "extent": (radius + wall + handle, (radius + wall) / math.cos(math.pi / 12), tall / 2),
            "region": {"radius": radius, "half": (tall - floor) / 2, "z": floor / 2}}


def _pan(d: Mapping[str, float]) -> dict[str, Any]:
    r, tall = d.get("radius", 0.12), d.get("height", 0.05)
    out = _cup(r, tall, 0.004)
    long = d.get("handle", 0.18)
    out["geoms"].append(_box("handle", (r + 0.004 + long / 2, 0, tall / 2 - 0.01), (long / 2, 0.01, 0.008)))
    out["extent"] = (r + 0.004 + long, out["extent"][1], tall / 2)
    return out


def _flat(*bars: tuple[str, float, float, float, float]) -> dict[str, Any]:
    """Cutlery lying on its face: bars ``(name, x, half x, half y, half z)`` along x."""
    geoms = [_box(name, (x, 0, 0), (hx, hy, hz)) for name, x, hx, hy, hz in bars]
    return {"geoms": geoms, "extent": (max(abs(x) + hx for _, x, hx, _, _ in bars), max(b[3] for b in bars), max(b[4] for b in bars))}


#: kind -> (shape builder, mass in kg, sliding friction, colour). The masses and frictions are typical values for a
#: film or a first trial, not measurements: give an object its own ``mass`` and ``friction`` where they matter.
WARE = {
    "mug": (lambda d: _cup(d.get("radius", 0.038), d.get("height", 0.095), 0.005, 0.03), 0.3, 0.4, "0.85 0.35 0.25 1"),
    "bowl": (lambda d: _cup(d.get("radius", 0.075), d.get("height", 0.06), 0.005), 0.35, 0.4, "0.9 0.88 0.8 1"),
    "plate": (lambda d: _cup(d.get("radius", 0.12), d.get("height", 0.02), 0.005), 0.5, 0.4, "0.95 0.95 0.95 1"),
    "pan": (_pan, 1.5, 0.3, "0.2 0.2 0.22 1"),
    "spoon": (lambda d: _flat(("stem", -0.02, 0.07, 0.005, 0.002), ("head", 0.07, 0.025, 0.018, 0.003)), 0.04, 0.3, STEEL),
    "fork": (lambda d: _flat(("stem", -0.02, 0.07, 0.005, 0.002), ("head", 0.07, 0.025, 0.012, 0.002)), 0.04, 0.3, STEEL),
    "knife": (lambda d: _flat(("stem", -0.055, 0.05, 0.009, 0.006), ("head", 0.055, 0.06, 0.012, 0.0015)), 0.07, 0.3, STEEL)}


def ware(kind: str, size: Mapping[str, float]) -> dict[str, Any]:
    build, mass, friction, rgba = WARE[kind]
    return {**build(size), "mass": mass, "friction": friction, "rgba": rgba}


# -- a moving part's servo -----------------------------------------------------------------------------------------

def volume(g: Mapping[str, Any]) -> float:
    h = g["half"]
    return 2 * math.pi * h[0] ** 2 * h[1] if g.get("type") == "cylinder" else 8 * h[0] * h[1] * h[2]


def part_inertia(part: Mapping[str, Any]) -> float:
    """The part's inertia about its joint (kg m2), or its mass for a slide (kg), from its shapes."""
    total, axis = 0.0, part["joint"]["axis"]
    for g in part["geoms"]:
        mass = g.get("density", 1000.0) * volume(g)
        if part["joint"]["type"] == "slide":
            total += mass
            continue
        h = g["half"] if g.get("type") != "cylinder" else (g["half"][0], g["half"][1], g["half"][0])
        for i in range(3):
            if not axis[i]:                                    # the axes of our parts are x, y or z
                total += mass * (g["pos"][i] ** 2 + h[i] ** 2 / 3)
    return total


def joint_feel(part: Mapping[str, Any], omega: float = 8.0) -> dict[str, float]:
    """Joint and servo numbers that suit the part's own inertia ``I``: an armature that keeps a light knob steady at
    a 2 ms step, light damping and friction, and a critically damped position servo of ``omega`` rad/s."""
    hinge = part["joint"]["type"] == "hinge"
    armature = 0.001 if hinge else 0.05
    inertia = part_inertia(part) + armature
    return {"armature": armature, "damping": inertia, "frictionloss": 0.3 * inertia, "kp": inertia * omega ** 2,
            "kv": 2 * inertia * omega}
