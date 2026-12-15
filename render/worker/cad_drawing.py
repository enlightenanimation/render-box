"""``cad.drawing``: a dimensioned three-view drawing of a part, projected from its STL in numpy with no CAD kernel.
Front, top and right-side views are laid out in third-angle projection on one sheet at one standard scale, each with
its two overall dimensions in millimetres, as out/drawing.svg; out/drawing.json holds the numbers. The lines are the
mesh's sharp and open edges, every one of them: an edge behind the part is drawn like one in front of it."""
from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any, Mapping



class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The mesh gave no drawing worth using."""


def read_stl(path: str) -> Any:
    """The file's triangles, through ``print_check.read_stl`` beside this file (loaded by path: the worker runs with
    this folder off ``sys.path``)."""
    import importlib.util  # noqa: PLC0415
    spec = importlib.util.spec_from_file_location("print_check", Path(__file__).with_name("print_check.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    try:
        return module.read_stl(path)
    except module.Absent as absent:
        raise Absent(str(absent)) from None
    except module.Failure as failure:
        raise Failure(str(failure)) from None

OUT = Path("out")
#: The most triangles one call reads.
MAX_TRIANGLES = 500_000
#: Vertices closer than this (mm) are one vertex when edges are joined.
WELD = 1e-5
#: Sheets, landscape, in millimetres; the margin kept clear on every side; the gap between views.
SHEETS = {"a4": (297.0, 210.0), "a3": (420.0, 297.0)}
MARGIN = 15.0
GAP = 24.0
#: The scales a drawing may be at, largest first (drawn mm for one part mm).
SCALES = (10.0, 5.0, 2.0, 1.0, 0.5, 0.2, 0.1, 0.05, 0.02, 0.01)
DEFAULTS = {"sheet": "a4", "crease_deg": 20.0}
#: Each view: the part axes that run right and up on the sheet.
VIEWS = {"front": (0, 2), "top": (0, 1), "side": (1, 2)}
_NUM = re.compile(r'<text class="dim" data-view="(\w+)" data-axis="([xyz])"[^>]*>([0-9.]+)</text>')


def feature_edges(tris: Any, crease_deg: float) -> Any:
    """The mesh edges a drawing shows, as an (n, 2, 3) array: an edge with one face (open), with more than two, or
    whose two faces turn by more than ``crease_deg``."""
    import numpy as np
    points, index = np.unique(np.round(tris.reshape(-1, 3) / WELD).astype(np.int64), axis=0, return_inverse=True)
    faces = index.reshape(-1, 3)
    cross = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    length = np.linalg.norm(cross, axis=1)
    keep = length > 0
    faces, normal = faces[keep], cross[keep] / length[keep, None]
    if not len(faces):
        raise Failure("the mesh has no triangle with an area")
    pairs = np.sort(np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]]), axis=1)
    owner = np.tile(np.arange(len(faces)), 3)
    order = np.lexsort((pairs[:, 1], pairs[:, 0]))
    pairs, owner = pairs[order], owner[order]
    start = np.concatenate([[True], np.any(pairs[1:] != pairs[:-1], axis=1)])
    first = np.flatnonzero(start)
    count = np.diff(np.concatenate([first, [len(pairs)]]))
    shown = count != 2
    two = np.flatnonzero(count == 2)
    turn = np.einsum("ij,ij->i", normal[owner[first[two]]], normal[owner[first[two] + 1]])
    shown[two] = turn < math.cos(math.radians(crease_deg))
    ends = pairs[first[shown]]
    return points[ends].astype(np.float64) * WELD


def segments(edges: Any, axes: tuple[int, int]) -> list[tuple[float, float, float, float]]:
    """One view's lines: the edges dropped onto two axes, without the ones seen end on and without repeats."""
    seen: set[tuple[float, float, float, float]] = set()
    for a, b in edges[:, :, list(axes)].round(4).tolist():
        if a == b:
            continue
        seen.add((*a, *b) if a <= b else (*b, *a))
    return sorted(seen)


def _fmt(value: float) -> str:
    return f"{value:.2f}".rstrip("0").rstrip(".")


def draw(tris: Any, sheet: str, crease_deg: float) -> tuple[str, dict[str, Any]]:
    """The sheet as SVG text, and its report."""
    low, high = tris.reshape(-1, 3).min(axis=0), tris.reshape(-1, 3).max(axis=0)
    size = high - low
    if not all(math.isfinite(v) for v in size) or min(size) <= 0:
        raise Failure("the mesh is flat or its bounds are not finite: a part has three extents above zero")
    width, height = SHEETS[sheet]
    need_w, need_h = size[0] + size[1], size[2] + size[1]
    room_w, room_h = width - 2 * MARGIN - GAP - 20, height - 2 * MARGIN - GAP - 20
    scale = next((s for s in SCALES if need_w * s <= room_w and need_h * s <= room_h), None)
    if scale is None:
        raise Failure(f"the part ({_fmt(size[0])} x {_fmt(size[1])} x {_fmt(size[2])} mm) fits no scale on {sheet}")
    edges = feature_edges(tris, crease_deg)
    # Third angle: the top view above the front view, the right-side view to its right.
    left, base = MARGIN + 14, height - MARGIN - 14
    origin = {"front": (left, base), "top": (left, base - size[2] * scale - GAP),
              "side": (left + size[0] * scale + GAP, base)}
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{_fmt(width)}mm" height="{_fmt(height)}mm" '
           f'viewBox="0 0 {_fmt(width)} {_fmt(height)}">',
           '<style>.edge{stroke:#000;stroke-width:0.35;fill:none;stroke-linecap:round}'
           '.ext{stroke:#000;stroke-width:0.13;fill:none}.dim{font:3.5px sans-serif;text-anchor:middle}'
           '.note{font:3.5px sans-serif}</style>',
           f'<rect x="0" y="0" width="{_fmt(width)}" height="{_fmt(height)}" fill="#fff"/>']
    views: dict[str, Any] = {}
    for name, (right, up) in VIEWS.items():
        ox, oy = origin[name]
        lines = segments(edges, (right, up))
        w, h = size[right] * scale, size[up] * scale
        out.append(f'<g class="view" data-view="{name}">')
        for x1, y1, x2, y2 in lines:
            out.append(f'<line class="edge" x1="{ox + (x1 - low[right]) * scale:.3f}" y1="{oy - (y1 - low[up]) * scale:.3f}" '
                       f'x2="{ox + (x2 - low[right]) * scale:.3f}" y2="{oy - (y2 - low[up]) * scale:.3f}"/>')
        # The width under the view, the height at its left, each on its own dimension line with extension lines.
        dy, dx = oy + 7, ox - 7
        out.append(f'<path class="ext" d="M{ox:.3f} {oy + 1:.3f}V{dy + 1.5:.3f}M{ox + w:.3f} {oy + 1:.3f}V{dy + 1.5:.3f}'
                   f'M{ox:.3f} {dy:.3f}H{ox + w:.3f}M{ox - 1:.3f} {oy:.3f}H{dx - 1.5:.3f}M{ox - 1:.3f} {oy - h:.3f}H{dx - 1.5:.3f}'
                   f'M{dx:.3f} {oy:.3f}V{oy - h:.3f}"/>')
        out.append(f'<text class="dim" data-view="{name}" data-axis="{"xyz"[right]}" x="{ox + w / 2:.3f}" y="{dy - 1:.3f}">'
                   f'{_fmt(size[right])}</text>')
        out.append(f'<text class="dim" data-view="{name}" data-axis="{"xyz"[up]}" x="{dx - 1:.3f}" y="{oy - h / 2:.3f}" '
                   f'transform="rotate(-90 {dx - 1:.3f} {oy - h / 2:.3f})">{_fmt(size[up])}</text>')
        out.append("</g>")
        views[name] = {"right_axis": "xyz"[right], "up_axis": "xyz"[up], "width_mm": round(float(size[right]), 4),
                       "height_mm": round(float(size[up]), 4), "lines": len(lines)}
    label = f"{_fmt(scale)}:1" if scale >= 1 else f"1:{_fmt(1 / scale)}"
    out.append(f'<text class="note" x="{MARGIN:.1f}" y="{MARGIN:.1f}">Scale {label}. Dimensions in mm. Third-angle '
               'projection: front, top above, right side.</text>')
    out.append("</svg>")
    report = {"schema": "render.cad_drawing.v1", "sheet": sheet, "sheet_mm": [width, height], "scale": label,
              "drawn_mm_per_mm": scale, "projection": "third_angle", "size_mm": [round(float(v), 4) for v in size],
              "triangles": int(len(tris)), "edges": int(len(edges)), "crease_deg": crease_deg, "views": views,
              "hidden_lines": "not separated: every sharp or open edge is drawn solid"}
    return "\n".join(out) + "\n", report


def read_back(svg: str, report: Mapping[str, Any]) -> list[str]:
    """What the written sheet says against the mesh: every view's two dimension texts must be the part's extents."""
    wrong = []
    found = {(view, axis): float(text) for view, axis, text in _NUM.findall(svg)}
    size = dict(zip("xyz", report["size_mm"]))
    for name, (right, up) in VIEWS.items():
        for axis in ("xyz"[right], "xyz"[up]):
            said = found.get((name, axis))
            if said is None or abs(said - size[axis]) > 0.005:
                wrong.append(f"{name} {axis}: the sheet says {said}, the mesh is {size[axis]}")
    return wrong


def drawing(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    unknown = set(params) - {"mesh", *DEFAULTS}
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    sheet = str(params.get("sheet", DEFAULTS["sheet"]))
    if sheet not in SHEETS:
        raise Refusal(f"params.sheet is one of {', '.join(SHEETS)}")
    tris = read_stl(str(params["mesh"]))
    if len(tris) > MAX_TRIANGLES:
        raise Failure(f"the mesh has {len(tris)} triangles: this drawing reads up to {MAX_TRIANGLES}")
    svg, report = draw(tris, sheet, float(params.get("crease_deg", DEFAULTS["crease_deg"])))
    wrong = read_back(svg, report)
    if wrong:
        raise Failure("the drawing's dimensions do not read back: " + "; ".join(wrong))
    report["dimensions_read_back"] = True
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "drawing.svg").write_text(svg)
    (OUT / "drawing.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"scale": report["scale"], "size_mm": report["size_mm"], "edges": report["edges"]}
