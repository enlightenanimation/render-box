"""``image.perspective``: a painting's horizon, focal length and camera tilt from lines marked on it.

A painting has no camera file, but its perspective still fixes one. Mark lines that are parallel in the painted world
(floor boards, a wall's top and bottom, the edges of a road, the sides of a tower) and group them by direction; the
lines of a group meet at its vanishing point. Two horizontal directions give the horizon, the line through their
vanishing points. Any two directions at right angles give the focal length: with the lens axis at the picture's middle
``c`` and vanishing points ``v1`` and ``v2``, ``f * f = -(v1 - c) . (v2 - c)``. This is plain projective geometry in
numpy, exact for exact lines; it reads no pixels, so the lines are the caller's reading of the painting.

The input file (``render.perspective_lines.v1``), in pixels from the top left:

    {"schema": "render.perspective_lines.v1", "size": [w, h],
     "groups": [{"axis": "x" | "y" | "up", "lines": [[x1, y1, x2, y2], ...]}, ...]}

``x`` and ``y`` are two horizontal directions at right angles (the two walls of a room, a road and a kerb across it);
``up`` is vertical. Give at least two groups of two or more lines. ``out/perspective.json`` holds each group's vanishing
point and ``spread_deg`` (how far its lines miss meeting: under half a degree is a consistent drawing), the horizon
(where it crosses the left and right edges, and its roll), ``focal_px``, the horizontal and vertical field of view,
and ``pitch_deg`` (positive looks down). What a pair of groups cannot fix is left null and named in ``unknown``.
"""
from __future__ import annotations

import json
import math
from collections.abc import Mapping
from pathlib import Path
from typing import Any

OUT = Path("out")
SCHEMA = "render.perspective_lines.v1"
AXES = ("x", "y", "up")
KNOWN = {"lines", "image"}
FOUND_MAX_SIDE = 1024        # pictures are read for lines at up to this many pixels a side
EDGE_FLOOR = 0.3             # Sobel magnitude (0 to 4 for a 0 to 1 picture) below which a pixel holds no edge
MIN_SHARE = 0.03             # a found segment is at least this share of the picture's longer side
THIN_PX = 0.8                # and its pixels stray at most this far (one standard deviation) from its axis
PICTURE_PIXELS = 40_000_000
FAR = 1e7


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """The call cannot be run as asked."""


class Failure(Exception):
    """The inputs gave no result worth using."""


def vanishing_point(lines: Any) -> tuple[Any, float]:
    """The point (homogeneous, unit length) nearest to all ``lines`` and the largest angle, in degrees, by which a
    line misses it (measured at the line's middle)."""
    import numpy as np  # noqa: PLC0415

    rows, mids, ways = [], [], []
    for x1, y1, x2, y2 in lines:
        a, b = np.array([x1, y1, 1.0]), np.array([x2, y2, 1.0])
        line = np.cross(a, b)
        norm = float(np.hypot(line[0], line[1]))
        if norm < 1e-9:
            raise Failure("a marked line has no length")
        rows.append(line / norm)
        mids.append((a[:2] + b[:2]) / 2)
        ways.append((b[:2] - a[:2]) / norm)
    point = np.linalg.svd(np.array(rows))[2][-1]
    spread = 0.0
    for mid, way in zip(mids, ways, strict=True):
        toward = point[:2] - point[2] * mid
        size = float(np.hypot(*toward))
        if size > 1e-12:
            sine = abs(float(way[0] * toward[1] - way[1] * toward[0])) / size
            spread = max(spread, math.degrees(math.asin(min(1.0, sine))))
    return point, spread


def solve(spec: Mapping[str, Any]) -> dict[str, Any]:
    """The report ``out/perspective.json`` holds, from a ``render.perspective_lines.v1`` object."""
    import numpy as np  # noqa: PLC0415

    if spec.get("schema") != SCHEMA:
        raise Failure(f"the lines file's schema is not {SCHEMA}")
    width, height = (float(v) for v in spec.get("size") or (0, 0))
    groups = spec.get("groups") or ()
    if width < 2 or height < 2 or not isinstance(groups, list):
        raise Failure("the lines file needs size [w, h] and groups")
    centre = np.array([width / 2, height / 2])
    points: dict[str, Any] = {}
    report_groups = []
    for group in groups:
        axis, lines = group.get("axis"), group.get("lines") or ()
        if axis not in AXES or axis in points or not 2 <= len(lines) <= 64 or any(len(line) != 4 for line in lines):
            raise Failure("each group has its own axis (x, y or up) and 2 to 64 lines [x1, y1, x2, y2]")
        point, spread = vanishing_point([[float(v) for v in line] for line in lines])
        finite = abs(point[2]) > 1e-12 and float(np.abs(point[:2] / point[2]).max()) < FAR
        points[axis] = point
        report_groups.append({"axis": axis, "lines": len(lines), "spread_deg": round(spread, 3),
                              "vanishing_point": [round(float(v), 2) for v in point[:2] / point[2]] if finite else None,
                              "at_infinity": not finite})
    if len(points) < 2:
        raise Failure("give at least two groups of lines: two directions fix a horizon or a focal length")
    unknown = []

    def finite_xy(axis: str) -> Any:
        point = points[axis]
        if abs(point[2]) < 1e-12 or float(np.abs(point[:2] / point[2]).max()) >= FAR:
            return None
        return point[:2] / point[2]

    focal = None
    for a, b in (("x", "y"), ("x", "up"), ("y", "up")):
        if a in points and b in points and finite_xy(a) is not None and finite_xy(b) is not None:
            square = -float((finite_xy(a) - centre) @ (finite_xy(b) - centre))
            if square > 1.0:
                focal = math.sqrt(square)
                break
    if focal is None:
        unknown.append("focal_px: it needs two groups at right angles whose lines both converge, on opposite sides of the middle")
    horizon = None
    if "x" in points and "y" in points:
        horizon = np.cross(points["x"], points["y"])
    elif "up" in points and ("x" in points or "y" in points):
        level = points["x"] if "x" in points else points["y"]
        up = points["up"]
        # The horizon is at right angles to the line from the middle to the vertical vanishing point.
        normal = up[:2] - up[2] * centre
        horizon = np.array([normal[0], normal[1], 0.0])
        horizon[2] = -float(horizon[:2] @ level[:2]) / level[2] if abs(level[2]) > 1e-12 else 0.0
        if abs(level[2]) <= 1e-12:
            horizon = None
    edges = roll = pitch = None
    if horizon is not None and abs(horizon[1]) > 1e-12:
        size = float(np.hypot(horizon[0], horizon[1]))
        horizon = horizon / size * (1.0 if horizon[1] > 0 else -1.0)

        def at(x: float) -> float:
            return float(-(horizon[0] * x + horizon[2]) / horizon[1])

        edges = [round(at(0.0), 2), round(at(width), 2)]
        roll = round(math.degrees(math.atan2(-horizon[0], horizon[1])), 3)
        if focal:
            pitch = round(math.degrees(math.atan(float(horizon[:2] @ centre + horizon[2]) / focal)), 3)
    else:
        unknown.append("horizon: it needs the x and y groups, or the up group with one of them converging")
    if focal and pitch is None:
        unknown.append("pitch_deg: it needs the horizon")
    return {"schema": "render.perspective.v1", "op": "image.perspective", "size": [width, height], "groups": report_groups,
            "horizon_y_at_left_and_right": edges, "roll_deg": roll,
            "focal_px": round(focal, 2) if focal else None,
            "fov_x_deg": round(math.degrees(2 * math.atan(width / 2 / focal)), 3) if focal else None,
            "fov_y_deg": round(math.degrees(2 * math.atan(height / 2 / focal)), 3) if focal else None,
            "pitch_deg": pitch, "unknown": unknown,
            "assumes": "the lens axis at the picture's middle and square pixels: a cropped painting breaks the first"}


def perspective(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/perspective.json``."""
    try:
        import numpy  # noqa: F401, PLC0415
    except ImportError:
        raise Absent("this image lacks numpy") from None
    unknown = sorted(set(params) - KNOWN)
    if unknown:
        raise Refusal(f"params.{unknown[0]} is not a setting of image.perspective")
    if bool(params.get("lines")) == bool(params.get("image")):
        raise Refusal("name lines (a render.perspective_lines.v1 file) or image (a picture to find them in), not both")
    if params.get("image"):
        spec, found = lines_from_picture(str(params["image"]))
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "lines.json").write_text(json.dumps(spec, indent=1) + "\n")
        try:
            report = solve(spec)
        except Failure as failure:
            raise Failure(f"{failure} (found in the picture: mark the lines yourself and pass lines)") from None
        report["found"] = found
        (OUT / "perspective.json").write_text(json.dumps(report, indent=1) + "\n")
        return report
    name = str(params.get("lines") or "")
    try:
        spec = json.loads(Path(name).read_text())
    except (OSError, ValueError):
        raise Failure(f"{name} is not a JSON file") from None
    if not isinstance(spec, dict):
        raise Failure(f"{name} is not a {SCHEMA} object")
    try:
        report = solve(spec)
    except (TypeError, ValueError, AttributeError) as error:
        raise Failure(f"{name} is not a {SCHEMA} file: {error}") from None
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "perspective.json").write_text(json.dumps(report, indent=1) + "\n")
    return report


def lines_from_picture(name: str) -> tuple[dict[str, Any], dict[str, Any]]:
    """A ``render.perspective_lines.v1`` object read from a picture: its straight edges, grouped by the point they meet
    at, the most nearly vertical group (within 20 degrees) as ``up`` and the two best supported others as ``x`` and
    ``y``. Written as ``out/lines.json`` so a person can look, fix a group by hand and pass it back as lines."""
    try:
        import numpy as np  # noqa: PLC0415
        from PIL import Image  # noqa: PLC0415
    except ImportError:
        raise Absent("this image lacks numpy or Pillow") from None
    try:
        with Image.open(name) as opened:
            if opened.size[0] * opened.size[1] > PICTURE_PIXELS:
                raise Failure(f"{name} is {opened.size[0]}x{opened.size[1]}: up to {PICTURE_PIXELS} pixels")
            picture = opened.convert("RGB")
    except (OSError, ValueError):
        raise Failure(f"{name} is not a picture") from None
    rows, scale = find_segments(picture)
    groups = vanishing_groups(rows, 2.0 / scale) if len(rows) >= 4 else []
    tilts = []
    for members in groups:
        chosen = rows[members]
        angle = np.degrees(np.arctan2(chosen[:, 3] - chosen[:, 1], chosen[:, 2] - chosen[:, 0])) % 180
        tilts.append(float(np.median(np.abs(angle - 90))))
    named: list[dict[str, Any]] = []
    upright = [k for k in range(len(groups)) if tilts[k] < 20]
    if upright:
        named.append({"axis": "up", "members": groups[min(upright, key=lambda k: tilts[k])]})
    level = [k for k in range(len(groups)) if k not in upright][:2]
    named += [{"axis": axis, "members": groups[k]} for axis, k in zip(("x", "y"), level)]
    spec_groups = []
    for group in named:
        members = group["members"]
        span = np.linalg.norm(rows[members, 2:] - rows[members, :2], axis=1)
        longest = members[np.argsort(-span)][:64]
        spec_groups.append({"axis": group["axis"], "lines": [[round(float(v), 2) for v in rows[k]] for k in longest]})
    if len(spec_groups) < 2:
        raise Failure(f"{name} shows {len(rows)} straight edges in {len(groups)} directions that meet: a painting "
                      "with soft or curved edges needs its lines marked by hand (pass lines)")
    spec = {"schema": SCHEMA, "size": list(picture.size), "groups": spec_groups}
    found = {"file": "out/lines.json", "segments": int(len(rows)), "grouped": [len(g["lines"]) for g in spec_groups],
             "method": "line-support regions (steep, one-way brightness change) fitted as segments, grouped by RANSAC "
                       "on the point they meet; x and y are not told apart, so swap them if it matters"}
    return spec, found


def find_segments(picture):
    """Straight edges in a picture as [x1, y1, x2, y2] rows in its own pixels, by line-support regions (as LSD finds
    them): neighbouring pixels whose brightness changes steeply in nearly one direction join one region, and a region
    long and thin enough is a segment along its weighted principal axis. Both sides of a drawn line change in opposite
    directions, so they stay two segments. Returns the rows and the scale they were found at."""
    import numpy as np
    from PIL import Image

    width, height = picture.size
    scale = min(1.0, FOUND_MAX_SIDE / max(width, height))
    small = picture.convert("L").resize((max(8, round(width * scale)), max(8, round(height * scale))), Image.BILINEAR)
    g = np.asarray(small, dtype=np.float64) / 255.0
    h, w = g.shape
    p = np.pad(g, 1, mode="edge")
    gx = (p[:-2, 2:] + 2 * p[1:-1, 2:] + p[2:, 2:]) - (p[:-2, :-2] + 2 * p[1:-1, :-2] + p[2:, :-2])
    gy = (p[2:, :-2] + 2 * p[2:, 1:-1] + p[2:, 2:]) - (p[:-2, :-2] + 2 * p[:-2, 1:-1] + p[:-2, 2:])
    mag = np.hypot(gx, gy)
    strong = mag > max(EDGE_FLOOR, float(np.percentile(mag, 85)))
    turn = np.round(np.arctan2(gy, gx) / (2 * np.pi) * 32).astype(int) % 32
    flat = np.arange(h * w).reshape(h, w)
    pairs = []
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        a = (slice(0, h - dy), slice(max(0, -dx), w - max(0, dx)))
        b = (slice(dy, h), slice(max(0, dx), w - max(0, -dx)))
        same = strong[a] & strong[b] & (((turn[a] - turn[b]) % 32 <= 1) | ((turn[b] - turn[a]) % 32 <= 1))
        pairs.append(np.stack([flat[a][same], flat[b][same]], axis=1))
    pairs = np.concatenate(pairs)
    parent = np.arange(h * w)
    for _ in range(200):                         # hook each pair to the smaller root, then shortcut, until still
        before = parent.copy()
        ra, rb = parent[pairs[:, 0]], parent[pairs[:, 1]]
        low = np.minimum(ra, rb)
        np.minimum.at(parent, ra, low)
        np.minimum.at(parent, rb, low)
        for _ in range(8):
            parent = parent[parent]
        if np.array_equal(parent, before):
            break
    ys, xs = np.nonzero(strong)
    label = parent[flat[ys, xs]]
    roots, region = np.unique(label, return_inverse=True)
    weight = mag[ys, xs]
    count = np.bincount(region)
    total = np.bincount(region, weight)
    mx, my = np.bincount(region, weight * xs) / total, np.bincount(region, weight * ys) / total
    dx_, dy_ = xs - mx[region], ys - my[region]
    sxx, syy = np.bincount(region, weight * dx_ * dx_) / total, np.bincount(region, weight * dy_ * dy_) / total
    sxy = np.bincount(region, weight * dx_ * dy_) / total
    spread = np.sqrt(((sxx - syy) / 2) ** 2 + sxy ** 2)
    major, minor = (sxx + syy) / 2 + spread, np.maximum((sxx + syy) / 2 - spread, 0.0)
    angle = 0.5 * np.arctan2(2 * sxy, sxx - syy)
    ux, uy = np.cos(angle), np.sin(angle)
    along = dx_ * ux[region] + dy_ * uy[region]
    lo, hi = np.full(len(roots), np.inf), np.full(len(roots), -np.inf)
    np.minimum.at(lo, region, along)
    np.maximum.at(hi, region, along)
    length = hi - lo
    min_len = max(12.0, MIN_SHARE * max(w, h))
    good = (length >= min_len) & (np.sqrt(minor) <= THIN_PX) & (count >= 0.5 * length) & (major > 0)
    rows = np.stack([mx + lo * ux, my + lo * uy, mx + hi * ux, my + hi * uy], axis=1)[good] / scale
    return rows, scale


def vanishing_groups(seg, tol):
    """Segments that meet at one point, up to three groups, by RANSAC: a segment fits a point when its end lies within
    ``tol`` pixels of the line from its middle to that point, so a short segment's pixel noise is forgiven."""
    import numpy as np
    a, b = seg[:, :2], seg[:, 2:]
    length = np.linalg.norm(b - a, axis=1)
    home = np.c_[(a + b) / 2, np.ones(len(a))]
    lines = np.cross(np.c_[a, np.ones(len(a))], np.c_[b, np.ones(len(b))])
    lines /= np.linalg.norm(lines[:, :2], axis=1)[:, None]
    dice = np.random.default_rng(0)
    left, found = np.arange(len(seg)), []

    def fits(v, which):
        through = np.cross(home[which], v)
        size = np.linalg.norm(through[:, :2], axis=1)
        return np.abs((through[:, :2] * a[which]).sum(axis=1) + through[:, 2]) <= tol * np.maximum(size, 1e-12)

    def fits_px(v, which, px):
        through = np.cross(home[which], v)
        size = np.linalg.norm(through[:, :2], axis=1)
        return np.abs((through[:, :2] * a[which]).sum(axis=1) + through[:, 2]) <= px * np.maximum(size, 1e-12)

    def meet(which):
        weighted = lines[which] * length[which, None] ** 2
        return np.linalg.svd(weighted, full_matrices=False)[2][-1]

    for _ in range(3):
        if len(left) < 3:
            break
        weight = length[left] / length[left].sum()
        best, best_score = None, 0.0
        for _ in range(1500):
            i, j = dice.choice(left, 2, replace=False, p=weight)
            v = np.cross(lines[i], lines[j])
            if not np.any(v):
                continue
            score = length[left][fits(v, left)].sum()
            if score > best_score:
                best, best_score = v, score
        if best is None:
            break
        members = left[fits(best, left)]
        for _ in range(2):                       # refit on the members, then keep only those close to it
            if len(members) < 3:
                break
            members = left[fits(meet(members), left)]
        tight = members[fits_px(meet(members), members, tol / 2)] if len(members) >= 3 else members
        members = tight if len(tight) >= 2 else members
        if len(members) < 3:
            break
        found.append(members)
        left = np.setdiff1d(left, members)
    return found
