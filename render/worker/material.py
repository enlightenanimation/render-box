"""``material.synth``: a tileable physically based material from a small graph of physical names, and its checks.

A language model names real materials ("Brick" with "Concrete" joints, "Iron" with "Rust" patches) from the measured
table ``images/pb_materials.json`` (Physically Based, CC0-1.0: linear sRGB albedo, metalness, roughness, IOR, the
metals' F82 tint) and a pattern; this module draws the maps with NumPy and checks them. The method follows hypbr's
(MIT, method only: exact-periodic noise, so every map tiles by construction); hypbr itself is not installed.

The graph (``studio.material_graph.v1``)::

    {"schema": "studio.material_graph.v1", "name": "old_wall", "size": 1024, "seed": 7, "tile_m": 2.0,
     "base": "Brick", "pattern": "bricks", "second": "Concrete", "rows": 16, "cols": 4, "joint": 0.08,
     "variation": 0.15, "roughness_variation": 0.1, "relief_mm": 6, "dirt": 0.2, "objects": ["Wall"]}

``pattern`` is ``none`` (the base alone, with noise), ``noise`` (patches of ``second`` where fBm noise passes
``amount``), ``bricks`` (``rows`` x ``cols``, every other row offset by half, ``joint`` the joint's share of a brick's
height, ``second`` the joint), ``tiles`` (the same, unoffset) or ``cells`` (about ``cells`` stones with ``second``
between them). ``scale`` is the noise's base period in cells across the tile.

Writes ``out/albedo.png`` (sRGB), ``out/normal.png`` (OpenGL, green up), ``out/roughness.png``, ``out/metallic.png``,
``out/height.png`` (16-bit), ``out/preview.png`` (the albedo tiled 2 x 2, half size, so a seam shows),
``out/material.json`` (``studio.material.v1``: each material's measured values and the maps), ``out/pb_material.py``
with ``out/pb_materials.json`` (the Blender helper, ``pb_material(name)``, and its table) and ``out/metrics.json``.

**Checks**: blockers ``seamless`` (on every map, the mean step across the wrap edge is no larger than ``SEAM_LIMIT``
times the largest mean step between neighbouring rows or columns inside the map, ``seam_ratio``) and
``physical_range`` (every albedo texel within ``ALBEDO_BAND`` of the measured span of the materials used, the albedo's
mean within ``MEAN_TOLERANCE`` of their coverage-weighted measured mean, metalness inside their measured values and
the roughness mean within ``ROUGHNESS_TOLERANCE`` of theirs); warning ``normals_unit`` (the decoded normals' length).
"""
from __future__ import annotations

import difflib
import hashlib
import importlib.util
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any, Mapping, Sequence

try:
    from .. import run_record as rr
except ImportError:   # loaded by path (``-I``)
    _spec = importlib.util.spec_from_file_location("render_run_record", Path(__file__).resolve().parent.parent / "run_record.py")
    rr = importlib.util.module_from_spec(_spec)
    sys.modules[_spec.name] = rr
    _spec.loader.exec_module(rr)

OP = "material.synth"
TOOL = "render-box material v1"
SCHEMA = "studio.material_graph.v1"
TABLE_PATH = Path(__file__).resolve().parent.parent / "images" / "pb_materials.json"
HELPER = Path(__file__).with_name("pb_material.py")
PATTERNS = ("none", "noise", "bricks", "tiles", "cells")
SIZES = (128, 256, 512, 1024, 2048)
#: A map tiles when its wrap edge steps no more than this times its largest inner step (``seam_ratio``).
SEAM_LIMIT = 1.25
#: Albedo texels stay within [low x darkest, high x brightest] channel of the measured materials used; the mean stays
#: within this share (plus 0.01) of their coverage-weighted measured mean.
ALBEDO_BAND, MEAN_TOLERANCE, ROUGHNESS_TOLERANCE = (0.3, 1.5), 0.25, 0.25
MAPS = ("albedo", "normal", "roughness", "metallic", "height")


class MaterialFailure(Exception):
    """The graph cannot be drawn: it fails naming why."""


def fail(reason: str) -> None:
    raise MaterialFailure(reason)


# -- the measured table --------------------------------------------------------------------------------------------------

def load_table(path: Path | None = None) -> dict[str, dict[str, Any]]:
    """``{name: {category, color, metalness, roughness, ior?, f82?, transmission?}}`` from the CC0 table."""
    return json.loads((path or TABLE_PATH).read_text())["materials"]


def lookup(table: Mapping[str, Mapping[str, Any]], name: Any) -> tuple[str, Mapping[str, Any]]:
    """The table's own name and row for ``name`` (case and spacing ignored), or ``BAD_INPUT`` naming the closest."""
    if not isinstance(name, str) or not name.strip():
        fail("BAD_INPUT a material is named by the table's name, for example Brick or Stainless Steel")
    key = " ".join(name.split()).lower()
    for real, row in table.items():
        if real.lower() == key:
            return real, row
    near = difflib.get_close_matches(name, list(table), n=3, cutoff=0.5)
    fail(f"BAD_INPUT no measured material {name[:60]!r}" + (f"; nearest: {', '.join(near)}" if near else ""))
    return "", {}


def principled(row: Mapping[str, Any]) -> dict[str, Any]:
    """The Principled BSDF inputs the measured row sets (Blender 4 and later): base colour (linear, clipped to 1),
    metallic, roughness, IOR, the metals' F82 tint as Specular Tint, and transmission."""
    out = {"Base Color": [min(1.0, float(c)) for c in row["color"]] + [1.0], "Metallic": float(row["metalness"]),
           "Roughness": float(row["roughness"])}
    if "ior" in row:
        out["IOR"] = float(row["ior"])
    if "f82" in row and row["metalness"]:
        out["Specular Tint"] = [min(1.0, float(c)) for c in row["f82"]] + [1.0]
    if row.get("transmission"):
        out["Transmission Weight"] = float(row["transmission"])
    return out


# -- the graph -------------------------------------------------------------------------------------------------------------

def _num(doc: Mapping[str, Any], key: str, default: float, low: float, high: float, whole: bool = False) -> float:
    value = doc.get(key, default)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high or (
            whole and not isinstance(value, int)):
        fail(f"BAD_INPUT {key} is a {'whole ' if whole else ''}number from {low} to {high}")
    return value


def read_graph(doc: Any, table: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """The graph with its defaults, its materials resolved by name, or ``BAD_INPUT`` naming the field."""
    if not isinstance(doc, dict) or doc.get("schema", SCHEMA) != SCHEMA:
        fail(f"BAD_INPUT the graph is a {SCHEMA} object")
    known = {"schema", "name", "size", "seed", "tile_m", "base", "pattern", "second", "rows", "cols", "joint", "cells",
             "amount", "scale", "variation", "roughness_variation", "relief_mm", "dirt", "objects"}
    if set(doc) - known:
        fail(f"BAD_INPUT the graph has no field {sorted(set(doc) - known)[0]}")
    name = doc.get("name", "material")
    if not isinstance(name, str) or not name.replace("_", "").replace("-", "").isalnum() or len(name) > 40:
        fail("BAD_INPUT name is letters, digits, _ and - (at most 40)")
    size = doc.get("size", 1024)
    if size not in SIZES:
        fail(f"BAD_INPUT size is one of {', '.join(map(str, SIZES))}")
    pattern = doc.get("pattern", "none")
    if pattern not in PATTERNS:
        fail(f"BAD_INPUT pattern is one of {', '.join(PATTERNS)}")
    base_name, base = lookup(table, doc.get("base"))
    second_name, second = (None, None)
    if pattern in ("bricks", "tiles", "cells") or "second" in doc:
        if pattern == "none":
            fail("BAD_INPUT second is the joint, edge or patch material of a pattern; pattern none has none")
        second_name, second = lookup(table, doc.get("second"))
    g = {"name": name, "size": size, "pattern": pattern, "base": base_name, "second": second_name,
         "seed": int(_num(doc, "seed", 0, 0, 2 ** 31 - 1, whole=True)),
         "tile_m": float(_num(doc, "tile_m", 1.0, 0.01, 100.0)),
         "rows": int(_num(doc, "rows", 16, 1, 256, whole=True)), "cols": int(_num(doc, "cols", 4, 1, 256, whole=True)),
         "joint": float(_num(doc, "joint", 0.08, 0.0, 0.5)), "cells": int(_num(doc, "cells", 36, 1, 1024, whole=True)),
         "amount": float(_num(doc, "amount", 0.3, 0.0, 1.0)), "scale": int(_num(doc, "scale", 6, 1, 64, whole=True)),
         "variation": float(_num(doc, "variation", 0.1, 0.0, 0.3)),
         "roughness_variation": float(_num(doc, "roughness_variation", 0.1, 0.0, 0.3)),
         "relief_mm": float(_num(doc, "relief_mm", 2.0, 0.0, 100.0)), "dirt": float(_num(doc, "dirt", 0.0, 0.0, 0.4))}
    if pattern == "bricks" and g["rows"] % 2:
        fail("BAD_INPUT rows is even for bricks: every other row is offset, and the tile wraps row to row")
    objects = doc.get("objects", [])
    if not isinstance(objects, list) or len(objects) > 64 or not all(isinstance(o, str) and 0 < len(o) <= 63 for o in objects):
        fail("BAD_INPUT objects lists at most 64 Blender object names")
    g["objects"] = objects
    g["rows_by_name"] = {base_name: dict(base), **({second_name: dict(second)} if second_name else {})}
    return g


# -- exact-periodic fields ---------------------------------------------------------------------------------------------------

def value_noise(np: Any, size: int, period: int, rng: Any) -> Any:
    """Smooth value noise in [0, 1] whose lattice of ``period`` x ``period`` cells wraps, so it tiles exactly."""
    grid = rng.random((period, period))
    x = np.arange(size) * period / size
    i0 = np.floor(x).astype(int)
    f = x - i0
    f = f * f * (3 - 2 * f)
    i0, i1 = i0 % period, (i0 + 1) % period
    top = grid[i0][:, i0] * (1 - f)[None, :] + grid[i0][:, i1] * f[None, :]
    bottom = grid[i1][:, i0] * (1 - f)[None, :] + grid[i1][:, i1] * f[None, :]
    return top * (1 - f)[:, None] + bottom * f[:, None]


def fbm(np: Any, size: int, period: int, rng: Any, octaves: int = 5) -> Any:
    """Octaves of ``value_noise`` at whole multiples of ``period``, normalised to [0, 1]."""
    total, weight, amp = np.zeros((size, size)), 0.0, 1.0
    for o in range(octaves):
        p = period * 2 ** o
        if p > size:
            break
        total += amp * value_noise(np, size, p, rng)
        weight += amp
        amp *= 0.5
    total /= weight
    return (total - total.min()) / max(1e-9, float(total.max() - total.min()))


def bricks(np: Any, size: int, rows: int, cols: int, joint: float, offset: bool) -> tuple[Any, Any]:
    """``(mask, unit)``: 1 on a brick and 0 in a joint (a soft edge one texel wide), and each brick's index. Joints sit
    across the cell edges, half on each side, so the wrap edge is joint to joint."""
    y = (np.arange(size) + 0.5) / size * rows
    row = np.floor(y).astype(int)
    fy = y - row
    x = (np.arange(size) + 0.5) / size * cols
    shift = ((row % 2) * 0.5 if offset else np.zeros_like(row, dtype=float))[:, None]
    xs = x[None, :] + shift
    col = np.floor(xs).astype(int) % cols
    fx = xs - np.floor(xs)
    half_y, half_x = joint / 2, joint * cols / rows / 2
    soft_y, soft_x = rows / size, cols / size

    def edge(frac, half, soft):
        d = np.minimum(frac, 1 - frac)
        return np.clip((d - half) / max(soft, 1e-9) + 0.5, 0, 1)

    mask = edge(fy, half_y, soft_y)[:, None] * edge(fx, half_x, soft_x)
    unit = row[:, None] * cols + col
    return mask, unit


def cells(np: Any, size: int, count: int, rng: Any) -> tuple[Any, Any, Any]:
    """``(edge, unit, f1)``: Worley cells on a wrapped ``g`` x ``g`` grid (one jittered point a cell, ``g`` from
    ``count``): the gap between the nearest two points (small at a border), the nearest point's index, the distance."""
    g = max(1, int(round(count ** 0.5)))
    pts = rng.random((g, g, 2))
    coords = (np.arange(size) + 0.5) / size * g
    cy, cx = np.floor(coords).astype(int), np.floor(coords).astype(int)
    best = np.full((size, size), np.inf)
    second = np.full((size, size), np.inf)
    unit = np.zeros((size, size), dtype=int)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            gy, gx = (cy + dy) % g, (cx + dx) % g
            py = (cy + dy)[:, None] + pts[gy][:, gx][..., 0]
            px = (cx + dx)[None, :] + pts[gy][:, gx][..., 1]
            d = np.hypot(py - coords[:, None], px - coords[None, :])
            idx = gy[:, None] * g + gx[None, :]
            closer = d < best
            second = np.where(closer, best, np.minimum(second, d))
            unit = np.where(closer, idx, unit)
            best = np.where(closer, d, best)
    return second - best, unit, best


def roll_gradient(np: Any, h: Any) -> tuple[Any, Any]:
    """Central differences with wrap: ``(d/dx, d/dy)`` in texels, y down the image."""
    return (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2


# -- drawing ------------------------------------------------------------------------------------------------------------------

def synth(np: Any, g: Mapping[str, Any]) -> dict[str, Any]:
    """The maps as float arrays: albedo (linear, HxWx3), roughness, metallic and height (HxW, 0 to 1), normal
    (HxWx3, unit, OpenGL), and ``coverage``, the base's share at each texel."""
    rng = np.random.default_rng(g["seed"])
    size, rows = g["size"], g["rows_by_name"]
    base, second = rows[g["base"]], rows.get(g["second"]) if g["second"] else None
    detail = fbm(np, size, g["scale"], rng)
    unit_tint = np.ones((size, size))
    if g["pattern"] in ("bricks", "tiles"):
        cover, unit = bricks(np, size, g["rows"], g["cols"], g["joint"], g["pattern"] == "bricks")
        tints = 1 + g["variation"] * (rng.random(int(unit.max()) + 1) * 2 - 1)
        tints /= tints.mean()   # the bricks' own tints average to the measured colour
        unit_tint = tints[unit]
        height = cover * (0.85 + 0.15 * detail)
    elif g["pattern"] == "cells":
        gap, unit, _ = cells(np, size, g["cells"], rng)
        across = max(1, int(round(g["cells"] ** 0.5)))   # the grid's cells across the tile: gap is in their units
        cover = np.clip(gap / max(g["joint"], 1.5 * across / size), 0, 1)
        tints = 1 + g["variation"] * (rng.random(int(unit.max()) + 1) * 2 - 1)
        tints /= tints.mean()
        unit_tint = tints[unit]
        height = np.sqrt(cover) * (0.85 + 0.15 * detail)
    elif g["pattern"] == "noise" and second is not None:
        patches = fbm(np, size, max(1, g["scale"] // 2), rng)
        cover = 1 - np.clip((patches - (1 - g["amount"])) / 0.06 + 0.5, 0, 1)
        height = 0.5 * detail + 0.5 * (1 - cover) * patches
    else:
        cover = np.ones((size, size))
        height = detail
    grain = 1 + g["variation"] * (detail - 0.5) * 2 * 0.5
    color_a = np.asarray(base["color"], dtype=float)
    color_b = np.asarray(second["color"], dtype=float) if second is not None else color_a
    albedo = (cover[..., None] * color_a * unit_tint[..., None] + (1 - cover[..., None]) * color_b) * grain[..., None]
    if g["dirt"]:
        cavity = np.clip(1 - height / max(1e-6, float(height.mean())), 0, 1)
        albedo *= (1 - 0.5 * g["dirt"] * cavity)[..., None]   # at most a fifth darker: grime, not a new material
    albedo = np.clip(albedo, 0, 1)
    rough_noise = fbm(np, size, g["scale"] * 2, rng)
    r_b = float(second["roughness"]) if second is not None else float(base["roughness"])
    roughness = cover * float(base["roughness"]) + (1 - cover) * r_b
    roughness = np.clip(roughness + g["roughness_variation"] * (rough_noise - 0.5) * 2 + g["dirt"] * 0.1 * (1 - cover),
                        0, 1)
    m_b = float(second["metalness"]) if second is not None else float(base["metalness"])
    metallic = cover * float(base["metalness"]) + (1 - cover) * m_b
    height = (height - height.min()) / max(1e-9, float(height.max() - height.min()))
    texel_m = g["tile_m"] / size
    dx, dy = roll_gradient(np, height * g["relief_mm"] / 1000.0)
    normal = np.stack([-dx / texel_m, dy / texel_m, np.ones_like(height)], axis=-1)   # +y up: rows run down
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    return {"albedo": albedo, "roughness": roughness, "metallic": metallic, "height": height, "normal": normal,
            "coverage": cover}


# -- the checks ---------------------------------------------------------------------------------------------------------------

def _eight_bit(image: Any) -> Any:
    """``image`` as 8-bit bands Pillow's chops take: a 16-bit map scaled down to 8 bits."""
    if image.mode in ("L", "RGB"):
        return image
    if image.mode in ("I;16", "I;16B", "I;16L", "I"):
        return image.convert("I").point(lambda v: v * (1 / 257)).convert("L")
    return image.convert("RGBA" if "A" in image.mode else "RGB")


def seam_ratio(image: Any) -> float:
    """How far a map's wrap edges step past its inner steps (Pillow only, on the map as stored): the mean step across
    its last column into its first (and last row into first), over the largest mean step between neighbouring columns
    (rows) inside it. At or below 1 tiles; a map that does not tile steps far more at its edge (a ramp 255 times, a
    cropped photo tens)."""
    from PIL import Image, ImageChops, ImageStat  # noqa: PLC0415

    img = _eight_bit(image)
    worst = 0.0
    for im in (img, img.transpose(Image.Transpose.TRANSPOSE)):   # columns, then rows as columns
        w, h = im.size
        if w < 3:
            continue
        bands = im.split()
        wrap = sum(ImageStat.Stat(ImageChops.difference(b.crop((0, 0, 1, h)), b.crop((w - 1, 0, w, h)))).mean[0]
                   for b in bands) / len(bands)
        inner = [0.0] * (w - 1)
        for b in bands:
            step = ImageChops.difference(b.crop((1, 0, w, h)), b.crop((0, 0, w - 1, h))).convert("F")
            means = step.resize((w - 1, 1), Image.Resampling.BOX)   # each column's mean step, as floats
            inner = [a + means.getpixel((x, 0)) / len(bands) for x, a in enumerate(inner)]
        worst = max(worst, wrap / max(max(inner), 1e-3) if wrap > 1e-3 else 0.0)
    return worst


def seam_check(images: Mapping[str, Any]) -> dict[str, Any]:
    """The ``seamless`` blocker over maps by name (Pillow images, as stored)."""
    ratios = {name: round(seam_ratio(img), 4) for name, img in images.items()}
    bad = {k: v for k, v in ratios.items() if v > SEAM_LIMIT}
    worst = max(ratios.values(), default=0.0)
    return rr.check("seamless", "blocker", "fail" if bad else "pass", worst, SEAM_LIMIT, tool=TOOL,
                    where=[{"t0": 0, "t1": 0, "map": k, "seam_ratio": v} for k, v in sorted(bad.items())],
                    reason=("these maps step at their wrap edge: " + ", ".join(sorted(bad))) if bad else None)


def physical_check(np: Any, maps: Mapping[str, Any], g: Mapping[str, Any]) -> dict[str, Any]:
    """The maps against the measured values of the materials they name (``ALBEDO_BAND``, ``MEAN_TOLERANCE``,
    ``ROUGHNESS_TOLERANCE``); the value is the albedo mean's distance from the measured mean over its tolerance (a
    channel past 1 fails)."""
    rows = [g["rows_by_name"][g["base"]]] + ([g["rows_by_name"][g["second"]]] if g["second"] else [])
    colors = np.asarray([[min(1.0, c) for c in r["color"]] for r in rows])
    cover = float(np.asarray(maps["coverage"]).mean()) if "coverage" in maps else 1.0
    weights = np.asarray([cover, 1 - cover][:len(rows)])
    weights = weights / max(1e-9, float(weights.sum()))
    want = (weights[:, None] * colors).sum(axis=0)
    albedo = np.asarray(maps["albedo"], dtype=float)
    # 0.002 below: 8-bit sRGB cannot hold the darkest measured albedos (MIT Black's 0.0005 stores as 0 or 0.0003)
    low, high = colors.min(axis=0) * ALBEDO_BAND[0] - 0.002, np.minimum(1.0, colors.max(axis=0) * ALBEDO_BAND[1] + 0.02)
    problems = []
    outside = float(((albedo < low - 1e-6) | (albedo > high + 1e-6)).any(axis=-1).mean())
    if outside > 0.001:
        problems.append({"t0": 0, "t1": 0, "map": "albedo", "share_outside_measured_span": round(outside, 4)})
    mean = albedo.reshape(-1, 3).mean(axis=0)
    excess = float((np.abs(mean - want) / (MEAN_TOLERANCE * want + 0.01)).max())   # 1 at the tolerance's edge
    if excess > 1:
        problems.append({"t0": 0, "t1": 0, "map": "albedo", "mean": [round(float(v), 4) for v in mean],
                         "measured": [round(float(v), 4) for v in want]})
    metal = np.asarray(maps["metallic"], dtype=float)
    mlo, mhi = min(float(r["metalness"]) for r in rows), max(float(r["metalness"]) for r in rows)
    if float(metal.min()) < mlo - 1e-6 or float(metal.max()) > mhi + 1e-6:
        problems.append({"t0": 0, "t1": 0, "map": "metallic", "range": [float(metal.min()), float(metal.max())],
                         "measured": [mlo, mhi]})
    rough_want = float((weights * np.asarray([float(r["roughness"]) for r in rows])).sum())
    rough_mean = float(np.asarray(maps["roughness"], dtype=float).mean())
    if abs(rough_mean - rough_want) > ROUGHNESS_TOLERANCE:
        problems.append({"t0": 0, "t1": 0, "map": "roughness", "mean": round(rough_mean, 4), "measured": rough_want})
    return rr.check("physical_range", "blocker", "fail" if problems else "pass", round(excess, 4), 1.0,
                    tool=TOOL, where=problems,
                    reason=("outside the measured values of " + ", ".join(sorted(g["rows_by_name"])))
                    if problems else None)


def normal_check(np: Any, normal8: Any) -> dict[str, Any]:
    n = np.asarray(normal8, dtype=float) / 255 * 2 - 1
    err = float(np.abs(np.linalg.norm(n, axis=-1) - 1).mean())
    return rr.check("normals_unit", "warning", "pass" if err <= 0.02 else "fail", round(err, 5), 0.02, tool=TOOL)


# -- files ---------------------------------------------------------------------------------------------------------------------

def to_srgb(np: Any, linear: Any) -> Any:
    x = np.clip(linear, 0, 1)
    return np.where(x <= 0.0031308, 12.92 * x, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def to_linear(np: Any, srgb: Any) -> Any:
    return np.where(srgb <= 0.04045, srgb / 12.92, np.power((srgb + 0.055) / 1.055, 2.4))


def encode(np: Any, maps: Mapping[str, Any]) -> dict[str, Any]:
    """The maps as the arrays their PNGs hold: 8-bit sRGB albedo, 8-bit normal, roughness and metallic, 16-bit height."""
    q8 = (lambda a: np.clip(np.round(a * 255), 0, 255).astype(np.uint8))
    return {"albedo": q8(to_srgb(np, maps["albedo"])), "normal": q8(maps["normal"] * 0.5 + 0.5),
            "roughness": q8(maps["roughness"]), "metallic": q8(maps["metallic"]),
            "height": np.clip(np.round(maps["height"] * 65535), 0, 65535).astype(np.uint16)}


def write_png(Image: Any, np: Any, path: Path, array: Any) -> None:
    if array.dtype == np.uint16:
        Image.fromarray(array.astype(np.int32), mode="I").convert("I;16").save(path)
    else:
        Image.fromarray(array).save(path)


def run(graph_doc: Any, out: Path, inputs: Mapping[str, str]) -> dict[str, Any]:
    """``material.synth``: every output under ``out``; returns the metrics document."""
    import numpy as np  # noqa: PLC0415 - the image's python.gfx
    from PIL import Image  # noqa: PLC0415

    table = load_table()
    g = read_graph(graph_doc, table)
    maps = synth(np, g)
    out.mkdir(parents=True, exist_ok=True)
    stored = encode(np, maps)
    for name in MAPS:
        write_png(Image, np, out / f"{name}.png", stored[name])
    half = Image.fromarray(stored["albedo"]).resize((g["size"] // 2, g["size"] // 2))
    preview = Image.new("RGB", (g["size"], g["size"]))
    for x in (0, g["size"] // 2):
        for y in (0, g["size"] // 2):
            preview.paste(half, (x, y))
    preview.save(out / "preview.png")
    # The checks read the maps as stored, 8 and 16 bit: what a renderer will sample.
    read = {"albedo": to_linear(np, stored["albedo"] / 255.0), "roughness": stored["roughness"] / 255.0,
            "metallic": stored["metallic"] / 255.0, "coverage": maps["coverage"]}
    checks = [seam_check({name: Image.open(out / f"{name}.png") for name in MAPS}), physical_check(np, read, g),
              normal_check(np, stored["normal"])]
    shutil.copyfile(HELPER, out / "pb_material.py")
    shutil.copyfile(TABLE_PATH, out / "pb_materials.json")
    doc = {"schema": "studio.material.v1", "name": g["name"], "size": g["size"], "tile_m": g["tile_m"],
           "pattern": g["pattern"], "base": g["base"], "second": g["second"], "objects": g["objects"],
           "relief_mm": g["relief_mm"], "maps": {name: f"{name}.png" for name in MAPS},
           "colour_space": {"albedo": "sRGB", "normal": "Non-Color (OpenGL, green up)", "roughness": "Non-Color",
                            "metallic": "Non-Color", "height": "Non-Color (16-bit, 0 to relief_mm)"},
           "materials": {name: {"measured": dict(row), "principled": principled(row)}
                         for name, row in g["rows_by_name"].items()},
           "coverage": round(float(maps["coverage"].mean()), 4),
           "source": json.loads(TABLE_PATH.read_text())["source"]}
    (out / "material.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    quality = {"seamless": max(0.0, min(1.0, 1 - checks[0]["value"] / (2 * SEAM_LIMIT)))}
    thresholds = {"seam_limit": SEAM_LIMIT, "albedo_band": list(ALBEDO_BAND), "mean_tolerance": MEAN_TOLERANCE,
                  "roughness_tolerance": ROUGHNESS_TOLERANCE}
    return write_metrics(out, checks, quality, thresholds, dict(inputs))


def code_digest() -> str:
    h = hashlib.sha256()
    for path in (Path(__file__), HELPER, TABLE_PATH, Path(rr.__file__)):
        if path.is_file():
            h.update(path.read_bytes())
    return h.hexdigest()


def write_metrics(out: Path, checks: Sequence[Mapping[str, Any]], quality: Mapping[str, float],
                  thresholds: Mapping[str, Any], inputs: Mapping[str, str]) -> dict[str, Any]:
    doc = rr.metrics_doc(OP, inputs=inputs, thresholds=thresholds, checks=checks, code_digest=code_digest(),
                         quality=quality)
    problems = rr.metrics_problems(doc)
    if problems:
        fail(f"the report breaks its rules: {problems[0]}")
    text = json.dumps(doc, sort_keys=True, indent=1) + "\n"
    (out / "metrics.json").write_text(text)
    folder = os.environ.get("RENDER_OP_RUN")
    if folder and Path(folder).is_dir():
        (Path(folder) / "metrics.json").write_text(text)
    return doc


def verb_material_synth(spec: Mapping[str, Any]) -> dict[str, Any]:
    """``tool_run.py material_synth``: ``params.graph`` (one of the call's inputs) drawn into ``out/``."""
    name = spec["params"].get("graph")
    if not isinstance(name, str) or name not in spec.get("inputs", []):
        fail("BAD_INPUT params.graph names the graph .json among the call's inputs")
    try:
        doc = json.loads(Path(name).read_text())
    except (OSError, ValueError) as e:
        fail(f"BAD_INPUT the graph is not JSON: {e}")
    if "seed" in spec["params"]:
        doc = {**doc, "seed": spec["params"]["seed"]}
    return run(doc, Path("out"), {"graph": hashlib.sha256(Path(name).read_bytes()).hexdigest()})
