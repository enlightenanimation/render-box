"""Seven tools for painted, anime and drawn looks, each our own code with numpy and Pillow (``svg.strokes`` needs only
Python's standard library), none a model.

``image.shadow_threshold`` turns a few hand-painted face shadow masks, one for each light angle, into the one
threshold map an anime face shader reads: the light's angle against the map's value says lit or shaded, so the shadow
moves over the face in the shapes the artist drew. ``motion.step`` holds animation curves on twos or threes and steps
mouth shapes to a few levels. ``video.point_track`` follows chosen points through frames by matching a patch round
each. ``svg.strokes`` puts a drawing's paths in the order a pen would take, roughens them if asked, and writes an SVG
that draws itself on. ``video.steady_style`` takes frames painted one at a time and carries each painted frame
forward along the source footage's motion, so the paint stays on the surface instead of flickering.
``image.ink_flow`` drops ink into still water and lets a small fluid solver carry it. ``image.anime_fx`` draws
the drawn effects of anime and manga: speed lines, focus lines, impact frames and sparkles."""
from __future__ import annotations

import json
import math
import random
import re
import xml.etree.ElementTree as ElementTree
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
FRAMES_MAX = 120
MASKS_MAX = 16
POINTS_MAX = 64
MAX_PIXELS = 8_300_000
#: Rec. 709 weights for red, green and blue.
LUMA = (0.2126, 0.7152, 0.0722)
#: The share of a picture the masks may disagree on before they are refused as not nested.
UNNESTED_MAX = 0.01
#: Segments a curve of a path is cut into when it is drawn as lines.
CURVE_STEPS = 16


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """The call cannot be run as asked."""


class Failure(Exception):
    """An input gave no answer worth using."""


def _tools() -> tuple[Any, Any]:
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        raise Absent("this image lacks numpy or Pillow") from None
    return np, Image


def _only(params: Mapping[str, Any], allowed: set[str]) -> None:
    unknown = set(params) - allowed
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")


def _pictures(names: list[str], mode: str) -> list[Any]:
    """The named pictures as arrays of one size, in ``mode`` (Pillow's ``L`` or ``RGBA``)."""
    np, Image = _tools()
    arrays: list[Any] = []
    for name in names:
        try:
            with Image.open(str(name)) as opened:
                arrays.append(np.asarray(opened.convert(mode)))
        except (OSError, ValueError):
            raise Failure(f"{name} is not a picture") from None
        if arrays[-1].shape[:2] != arrays[0].shape[:2]:
            raise Failure(f"{name} is not one size with {names[0]}")
        if arrays[-1].shape[0] * arrays[-1].shape[1] > MAX_PIXELS:
            raise Failure(f"{name} has more than {MAX_PIXELS} pixels")
    return arrays


def _write_frames(np: Any, Image: Any, frames: list[Any]) -> None:
    folder = OUT / "frames"
    folder.mkdir(parents=True, exist_ok=True)
    for number, art in enumerate(frames, 1):
        Image.fromarray(np.ascontiguousarray(art)).save(folder / f"{number:04d}.png")


def _json(name: str, facts: Mapping[str, Any]) -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(json.dumps(facts, indent=1) + "\n")


# -- image.shadow_threshold -------------------------------------------------------------------------------------

def distance_to(np: Any, target: Any) -> Any:
    """Euclidean distance in px from every pixel to the nearest pixel where ``target`` is true (SciPy's exact
    transform; infinite everywhere when ``target`` is empty)."""
    try:
        from scipy import ndimage
    except ImportError:
        raise Absent("this image lacks SciPy") from None
    if not target.any():
        return np.full(target.shape, np.inf)
    return ndimage.distance_transform_edt(~target)


def shadow(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/shadow_map.png`` and ``out/shadow_map.json`` from ``params.masks``, lit (light) to shaded (dark)
    masks ordered from the light where the least of the face is lit to the light where the most is."""
    np, Image = _tools()
    _only(params, {"masks", "threshold", "bits"})
    names = list(params.get("masks") or [])
    if not 2 <= len(names) <= MASKS_MAX:
        raise Refusal(f"params.masks lists 2 to {MASKS_MAX} pictures, one for each light angle in order")
    threshold, bits = int(params.get("threshold", 128)), int(params.get("bits", 16))
    lit = [grey >= threshold for grey in _pictures(names, "L")]
    total, fixed = lit[0].size, 0
    for index in range(1, len(lit)):
        grown = lit[index] | lit[index - 1]
        fixed += int((grown & ~lit[index]).sum())
        lit[index] = grown
    if fixed > UNNESTED_MAX * total:
        raise Failure(f"the masks are not nested: {fixed} px lit in one mask are shaded in a later one. Each mask's "
                      "lit area holds every earlier one's, the light swinging one way only; draw the other side "
                      "as the mirror of the same map")
    if lit[0].all():
        raise Failure(f"{names[0]} is lit everywhere: the first mask is the light where the least of the face is lit")
    steps = len(lit) - 1
    value = np.ones(lit[0].shape)
    value[lit[0]] = 0.0
    for index in range(steps):
        band = lit[index + 1] & ~lit[index]
        if not band.any():
            continue
        near = distance_to(np, lit[index])[band]              # how far the shadow edge of this mask is
        far = distance_to(np, ~lit[index + 1])[band]          # and how far the next one's
        share = np.where(np.isinf(near), 1.0, near / np.maximum(near + far, 1e-9))
        value[band] = (index + share) / steps
    top = 65535 if bits == 16 else 255
    never = ~lit[-1]
    stored = np.round(value * (top - 1)).astype(np.uint16 if bits == 16 else np.uint8)
    stored[never] = top
    OUT.mkdir(exist_ok=True)
    Image.fromarray(stored).save(OUT / "shadow_map.png")
    shares = [round(float(mask.mean()), 4) for mask in lit]
    _json("shadow_map.json", {
        "op": "image.shadow_threshold", "masks": len(lit), "bits": bits, "never_lit": top,
        "mask_steps": [round(i / steps, 4) for i in range(len(lit))], "lit_share": shares,
        "unnested_px_joined": fixed,
        "read": f"a pixel is lit when the light's step s (0 at the first mask, 1 at the last) is at least its value "
                f"divided by {top - 1}; {top} is never lit"})
    return {"masks": len(lit), "bits": bits, "unnested_px_joined": fixed}


# -- motion.step ------------------------------------------------------------------------------------------------

def held(values: list[Any], hold: int) -> list[Any]:
    """Every frame showing the value of the last frame on the hold grid (0, hold, 2 hold ...)."""
    return [values[index - index % hold] for index in range(len(values))]


def stepped_level(value: float, levels: int) -> float:
    return round(round(min(max(float(value), 0.0), 1.0) * (levels - 1)) / (levels - 1), 4)


def step(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/<the file's name>`` and ``out/step.json``: ``params.file``'s curves held on ``hold`` and, for a face,
    stepped to ``levels``."""
    _only(params, {"file", "hold", "levels", "names"})
    source = Path(str(params.get("file") or ""))
    hold, levels = int(params.get("hold", 2)), params.get("levels")
    chosen = set(params.get("names") or [])
    changed = 0
    if source.name.endswith(".curves.jsonl"):
        if levels is not None or chosen:
            raise Refusal("params.levels and params.names step a face's shape weights; a .curves.jsonl holds bone "
                          "rotations, which are only held")
        try:
            rows = [json.loads(line) for line in source.read_text().splitlines() if line.strip()]
            # A figure's rows name a bone (motion.retarget, human.build), a cut-out puppet's a part (puppet.render).
            owner = [row["bone"] if "bone" in row else row["part"] for row in rows]
            table = {(who, row["ch"], int(row["f"])): row["v"] for who, row in zip(owner, rows)}
        except (OSError, ValueError, KeyError, TypeError):
            raise Failure(f"{source.name} is not a .curves.jsonl of {{bone or part, ch, f, v}} rows") from None
        out = []
        for who, row in zip(owner, rows):
            frame = int(row["f"])
            new = table.get((who, row["ch"], frame - frame % hold), row["v"])
            changed += new != row["v"]
            out.append({**row, "v": new})
        channels = len({(who, row["ch"]) for who, row in zip(owner, rows)})
        frames = 1 + max((int(row["f"]) for row in rows), default=-1)
        OUT.mkdir(exist_ok=True)
        (OUT / source.name).write_text("".join(json.dumps(row) + "\n" for row in out))
    else:
        try:
            doc = json.loads(source.read_text())
        except (OSError, ValueError):
            raise Failure(f"{source.name} is not JSON") from None
        if not isinstance(doc, dict) or doc.get("schema") != "render.face_curves.v1":
            raise Failure(f"{source.name} is neither a render.face_curves.v1 face.json nor a .curves.jsonl")
        known = set(doc.get("skin") or {}) | set(doc.get("tongue") or {})
        if chosen - known:
            raise Refusal(f"params.names lists {sorted(chosen - known)[0]}, which {source.name} does not carry")
        channels = 0
        for group in ("skin", "tongue"):
            for name, values in (doc.get(group) or {}).items():
                new = held(values, hold)
                if levels is not None and (not chosen or name in chosen):
                    new = [stepped_level(v, int(levels)) for v in new]
                changed += sum(a != b for a, b in zip(values, new))
                doc[group][name] = new
                channels += 1
        for key in ("jaw",):
            if isinstance(doc.get(key), list):
                doc[key] = held(doc[key], hold)
                channels += 1
        for side, values in (doc.get("eyes") or {}).items():
            doc["eyes"][side] = held(values, hold)
            channels += 1
        doc["stepped"] = {"hold": hold, "levels": levels, "names": sorted(chosen) or None}
        frames = int(doc.get("frames") or 0)
        OUT.mkdir(exist_ok=True)
        (OUT / source.name).write_text(json.dumps(doc, separators=(",", ":")) + "\n")
    _json("step.json", {"op": "motion.step", "file": source.name, "hold": hold, "levels": levels,
                        "channels": channels, "frames": frames, "values_changed": changed,
                        "basis": "frame i shows frame i - i % hold; levels round a weight to the nearest of that "
                                 "many even steps from 0 to 1"})
    return {"channels": channels, "hold": hold, "values_changed": changed}


# -- video.point_track ------------------------------------------------------------------------------------------

def _peak(scores: Any, at: int, axis_len: int, line: Any) -> float:
    """A parabola's top through the best score and its two neighbours, for a sub-pixel place."""
    if 0 < at < axis_len - 1:
        left, mid, right = float(line[at - 1]), float(line[at]), float(line[at + 1])
        bend = left - 2 * mid + right
        if bend < 0:
            return max(-0.5, min(0.5, 0.5 * (left - right) / bend))
    return 0.0


def match(np: Any, before: Any, now: Any, x: float, y: float, half: int, search: int) -> tuple[float, float, float] | None:
    """Where the patch round ``(x, y)`` in ``before`` best appears in ``now`` (normalised cross-correlation over
    ``search`` px each way) and its score; None when the patch or its search leaves the picture."""
    from numpy.lib.stride_tricks import sliding_window_view
    cx, cy = int(round(x)), int(round(y))
    height, width = before.shape
    reach = half + search
    if cx - reach < 0 or cy - reach < 0 or cx + reach >= width or cy + reach >= height:
        return None
    patch = before[cy - half:cy + half + 1, cx - half:cx + half + 1]
    patch = patch - patch.mean()
    spread = math.sqrt(float((patch * patch).sum()))
    if spread < 1e-6:
        return (x, y, 0.0)
    views = sliding_window_view(now[cy - reach:cy + reach + 1, cx - reach:cx + reach + 1], patch.shape)
    views = views - views.mean(axis=(2, 3), keepdims=True)
    cross = (views * patch).sum(axis=(2, 3))
    power = np.sqrt((views * views).sum(axis=(2, 3))) * spread
    scores = np.where(power > 1e-6, cross / np.maximum(power, 1e-6), 0.0)
    row, column = np.unravel_index(int(np.argmax(scores)), scores.shape)
    dy = row - search + _peak(scores, row, scores.shape[0], scores[:, column])
    dx = column - search + _peak(scores, column, scores.shape[1], scores[row, :])
    return (x + dx, y + dy, float(scores[row, column]))


def _sample(np: Any, img: Any, x: Any, y: Any) -> Any:
    """``img`` read at the fractional places ``x``, ``y`` (bilinear, the edge repeated outside)."""
    h, w = img.shape
    x = np.clip(x, 0, w - 1.001)
    y = np.clip(y, 0, h - 1.001)
    x0, y0 = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = x - x0, y - y0
    return ((img[y0, x0] * (1 - fx) + img[y0, x0 + 1] * fx) * (1 - fy)
            + (img[y0 + 1, x0] * (1 - fx) + img[y0 + 1, x0 + 1] * fx) * fy)


def _mean_box(np: Any, a: Any, r: int) -> Any:
    """The mean of ``a`` over a (2r+1) square round each pixel, the edge repeated."""
    k = 2 * r + 1
    padded = np.pad(a, ((r + 1, r), (r + 1, r)), mode="edge").cumsum(0).cumsum(1)
    h, w = a.shape
    return (padded[k:k + h, k:k + w] - padded[:h, k:k + w] - padded[k:k + h, :w] + padded[:h, :w]) / (k * k)


def _half(np: Any, img: Any) -> Any:
    h, w = (img.shape[0] // 2) * 2, (img.shape[1] // 2) * 2
    return 0.25 * (img[0:h:2, 0:w:2] + img[1:h:2, 0:w:2] + img[0:h:2, 1:w:2] + img[1:h:2, 1:w:2])


def flow_pair(np: Any, a: Any, b: Any, *, radius: int = 4, rounds: int = 4, smallest: int = 24) -> Any:
    """Dense optical flow from grey picture ``a`` to ``b`` (float arrays of one size): coarse-to-fine Lucas-Kanade.
    A pyramid halves the pictures down to ``smallest`` px; at each level, from the coarser level's flow doubled, ``b``
    is warped back by the flow and each pixel solves the 2 x 2 system of brightness change over a (2r+1) window,
    ``rounds`` times, with a small damping where the window has no texture; the flow is then evened with the same
    window. Returns ``(h, w, 2)``: where each pixel of ``a`` moved to in ``b``, in px (x then y)."""
    pyramid = [(a, b)]
    while min(pyramid[-1][0].shape) >= 2 * smallest and len(pyramid) < 6:
        pyramid.append((_half(np, pyramid[-1][0]), _half(np, pyramid[-1][1])))
    flow = np.zeros((*pyramid[-1][0].shape, 2), dtype=np.float64)
    for level, (pa, pb) in enumerate(reversed(pyramid)):
        h, w = pa.shape
        if level:
            grown = np.repeat(np.repeat(flow, 2, axis=0), 2, axis=1) * 2.0
            flow = np.zeros((h, w, 2))
            flow[:grown.shape[0], :grown.shape[1]] = grown[:h, :w]
            if grown.shape[0] < h:
                flow[grown.shape[0]:, :] = flow[grown.shape[0] - 1:grown.shape[0], :]
            if grown.shape[1] < w:
                flow[:, grown.shape[1]:] = flow[:, grown.shape[1] - 1:grown.shape[1]]
        gy, gx = np.gradient(pa)
        sxx, syy, sxy = (_mean_box(np, v, radius) for v in (gx * gx, gy * gy, gx * gy))
        det = sxx * syy - sxy * sxy
        damp = 1e-2 * (sxx + syy).mean() + 1e-6
        ys, xs = np.mgrid[0:h, 0:w].astype(np.float64)
        for _ in range(rounds):
            warped = _sample(np, pb, xs + flow[..., 0], ys + flow[..., 1])
            dt = warped - pa
            bx, by = _mean_box(np, gx * dt, radius), _mean_box(np, gy * dt, radius)
            d = det + damp * (sxx + syy) + damp * damp
            flow[..., 0] -= ((syy + damp) * bx - sxy * by) / d
            flow[..., 1] -= ((sxx + damp) * by - sxy * bx) / d
        flow[..., 0], flow[..., 1] = _mean_box(np, flow[..., 0], 1), _mean_box(np, flow[..., 1], 1)
    return flow


def flow_agreement(np: Any, forward: Any, backward: Any, *, tolerance: float = 0.5) -> Any:
    """True where the backward flow, read where the forward flow lands, comes back within ``tolerance`` px plus 5% of
    the motion: the pixels the flow can be trusted on (the rest are occluded, out of frame, or flat)."""
    h, w = forward.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float64)
    tx, ty = xs + forward[..., 0], ys + forward[..., 1]
    inside = (tx >= 0) & (tx <= w - 1) & (ty >= 0) & (ty <= h - 1)
    bx, by = _sample(np, backward[..., 0], tx, ty), _sample(np, backward[..., 1], tx, ty)
    error = np.hypot(forward[..., 0] + bx, forward[..., 1] + by)
    return inside & (error <= tolerance + 0.05 * np.hypot(forward[..., 0], forward[..., 1]))


def dense(params: Mapping[str, Any]) -> dict[str, Any]:
    """``video.point_track`` with ``dense``: the flow of every pixel between each frame and the next, through the whole
    clip's frames, with forward-backward agreement. Writes ``out/flow.json`` and ``out/flow.npz``."""
    np, Image = _tools()
    _only(params, {"frames", "dense", "width"})
    names = list(params.get("frames") or [])
    if not 2 <= len(names) <= FRAMES_MAX:
        raise Refusal(f"params.frames lists 2 to {FRAMES_MAX} pictures in order")
    greys = _pictures(names, "L")
    height, width = greys[0].shape
    work = min(width, int(params.get("width", 480)))
    scale = width / work
    size = (work, max(8, round(height / scale)))
    small = [np.asarray(Image.fromarray(g).resize(size, Image.BILINEAR), dtype=np.float64) for g in greys]
    fields, steps = [], []
    for index in range(1, len(small)):
        forward = flow_pair(np, small[index - 1], small[index])
        backward = flow_pair(np, small[index], small[index - 1])
        good = flow_agreement(np, forward, backward)
        moved = np.hypot(forward[..., 0], forward[..., 1]) * scale
        trusted = moved[good] if good.any() else moved.ravel()
        steps.append({"frame": index + 1, "median_px": round(float(np.median(trusted)), 3),
                      "p95_px": round(float(np.percentile(trusted, 95)), 3),
                      "mean_dx_px": round(float(forward[..., 0][good].mean() * scale) if good.any() else 0.0, 3),
                      "mean_dy_px": round(float(forward[..., 1][good].mean() * scale) if good.any() else 0.0, 3),
                      "agreeing": round(float(good.mean()), 4)})
        fields.append(np.concatenate([forward * scale, good[..., None]], axis=2).astype(np.float16))
    OUT.mkdir(exist_ok=True)
    np.savez_compressed(OUT / "flow.npz", flow=np.stack(fields))
    agree = [s["agreeing"] for s in steps]
    _json("flow.json", {"op": "video.point_track", "mode": "dense", "frames": len(greys), "size": [width, height],
                        "field_size": list(size), "scale": round(scale, 6), "steps": steps,
                        "agreeing_median": round(float(np.median(agree)), 4),
                        "read": "flow.npz holds flow, shaped (frames - 1, field height, field width, 3): x and y of where "
                                "each field pixel of frame i + 1 moved to in frame i + 2, in px of the source frames, "
                                "then 1 where the backward flow agrees (trust it) and 0 where it does not (occluded, "
                                "out of frame or flat). steps are per frame pair, over the agreeing pixels"})
    return {"pairs": len(steps), "agreeing_median": round(float(np.median(agree)), 4)}


def track(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/tracks.json``: each of ``params.points`` followed through ``params.frames``; with ``params.dense``, the
    dense flow of the whole clip instead (``dense``)."""
    if params.get("dense"):
        return dense(params)
    np, _ = _tools()
    _only(params, {"frames", "points", "patch", "search", "min_score", "mesh"})
    names = list(params.get("frames") or [])
    if not 2 <= len(names) <= FRAMES_MAX:
        raise Refusal(f"params.frames lists 2 to {FRAMES_MAX} pictures in order")
    flat = list(params.get("points") or [])
    if not flat or len(flat) % 2 or len(flat) > 2 * POINTS_MAX:
        raise Refusal(f"params.points lists x then y of 1 to {POINTS_MAX} points, in px of the first frame")
    patch, search = int(params.get("patch", 21)), int(params.get("search", 16))
    if patch % 2 == 0:
        raise Refusal("params.patch is an odd number of px, so the point sits at its centre")
    least = float(params.get("min_score", 0.6))
    greys = [art.astype(np.float32) for art in _pictures(names, "L")]
    height, width = greys[0].shape
    if params.get("mesh") is not None:
        return mesh_track(np, greys, flat, list(params["mesh"]), patch, search, least)
    points = []
    for number in range(len(flat) // 2):
        x, y = float(flat[2 * number]), float(flat[2 * number + 1])
        if not (0 <= x < width and 0 <= y < height):
            raise Refusal(f"point {number + 1} at {x:g}, {y:g} is outside the {width}x{height} first frame")
        places: list[Any] = [[round(x, 3), round(y, 3)]]
        scores: list[Any] = [1.0]
        lost = None
        for index in range(1, len(greys)):
            found = None if lost else match(np, greys[index - 1], greys[index], x, y, patch // 2, search)
            if found is None or found[2] < least:
                lost = lost or index + 1
                places.append(None)
                scores.append(None if found is None else round(found[2], 4))
                continue
            x, y = found[0], found[1]
            places.append([round(x, 3), round(y, 3)])
            scores.append(round(found[2], 4))
        points.append({"id": number + 1, "track": places, "score": scores, "lost_at": lost})
    _json("tracks.json", {"op": "video.point_track", "frames": len(greys), "size": [width, height], "patch": patch,
                          "search": search, "min_score": least, "points": points,
                          "read": "track[i] is the point's place in frame i + 1 in px, null once lost; lost_at is the "
                                  "first frame, counted from 1, where it was not found"})
    return {"points": len(points), "lost": sum(1 for p in points if p["lost_at"])}


MESH_STRAY_PX = 4.0          # a mesh point whose step differs from its neighbours' by more than this is re-placed


def mesh_track(np: Any, greys: list[Any], flat: list[Any], mesh: list[Any], patch: int, search: int,
               least: float) -> dict[str, Any]:
    """``video.point_track`` with ``mesh [columns, rows]``: the points are a grid laid on a surface that bends (cloth,
    paper, skin, a flag), listed row by row. Each frame every point is matched as alone; then a point that was not
    found, scored under ``min_score``, or stepped unlike its grid neighbours (by more than ``MESH_STRAY_PX``) is placed
    by its found neighbours' mean step instead, so the grid stays whole through folds, blur and a point hidden for a
    while. The mesh is lost only in a frame where under half its points are found."""
    columns, rows = (int(v) for v in mesh) if len(mesh) == 2 else (0, 0)
    count = len(flat) // 2
    if columns < 2 or rows < 2 or columns * rows != count:
        raise Refusal(f"params.mesh is [columns, rows] of the grid the {count} points make, each at least 2, row by row")
    height, width = greys[0].shape
    at = np.array(flat, dtype=np.float64).reshape(count, 2)
    if (at[:, 0] < 0).any() or (at[:, 1] < 0).any() or (at[:, 0] >= width).any() or (at[:, 1] >= height).any():
        raise Refusal(f"a mesh point is outside the {width}x{height} first frame")
    near = [[r * columns + c for r, c in ((row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1))
             if 0 <= r < rows and 0 <= c < columns] for row in range(rows) for col in range(columns)]
    places, scores, placed = [at.round(3).tolist()], [[1.0] * count], [[False] * count]
    lost = None
    for index in range(1, len(greys)):
        step, score, good = np.zeros((count, 2)), [None] * count, np.zeros(count, dtype=bool)
        for k in range(count):
            found = match(np, greys[index - 1], greys[index], at[k, 0], at[k, 1], patch // 2, search)
            if found is not None:
                score[k] = round(found[2], 4)
                step[k] = (found[0] - at[k, 0], found[1] - at[k, 1])
                good[k] = found[2] >= least
        for k in range(count):                   # a step unlike every found neighbour's is a slip onto a look-alike
            friends = [n for n in near[k] if good[n]]
            if good[k] and len(friends) >= 2:
                good[k] = float(np.linalg.norm(step[k] - np.median(step[friends], axis=0))) <= MESH_STRAY_PX
        if good.sum() * 2 < count:
            lost = index + 1
            break
        fill = ~good
        for _ in range(max(columns, rows)):      # hidden points take their neighbours' step, spreading inwards
            known = ~fill
            for k in np.nonzero(fill)[0]:
                friends = [n for n in near[k] if known[n]]
                if friends:
                    step[k] = step[friends].mean(axis=0)
                    fill[k] = False
            if not fill.any():
                break
        step[fill] = np.median(step[good], axis=0)
        at = at + step
        places.append(at.round(3).tolist())
        scores.append(score)
        placed.append((~good).tolist())
    points = [{"id": k + 1, "track": [frame[k] for frame in places], "score": [frame[k] for frame in scores],
               "placed_by_mesh": [i + 1 for i, frame in enumerate(placed) if frame[k]], "lost_at": lost}
              for k in range(count)]
    _json("tracks.json", {"op": "video.point_track", "frames": len(greys), "size": [width, height], "patch": patch,
                          "search": search, "min_score": least, "mesh": [columns, rows], "points": points,
                          "read": "track[i] is the point's place in frame i + 1 in px; placed_by_mesh lists the frames, "
                                  "counted from 1, where the point was not matched and its grid neighbours placed it; "
                                  "lost_at is the frame where under half the grid was found, and tracks end there"})
    return {"points": count, "mesh": [columns, rows], "placed": int(sum(sum(frame) for frame in placed)),
            "lost_at": lost}


# -- svg.strokes ------------------------------------------------------------------------------------------------

_NUMBER = r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?"
_TOKEN = re.compile(rf"[MmLlHhVvCcSsQqTtAaZz]|{_NUMBER}")
_COLOUR = re.compile(r"#[0-9a-fA-F]{3,8}|[a-zA-Z]{3,20}|rgba?\([0-9., %]+\)")
Matrix = tuple[float, float, float, float, float, float]
IDENTITY: Matrix = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


def _times(m: Matrix, n: Matrix) -> Matrix:
    a, b, c, d, e, f = m
    p, q, r, s, t, u = n
    return (a * p + c * q, b * p + d * q, a * r + c * s, b * r + d * s, a * t + c * u + e, b * t + d * u + f)


def transform(text: str | None) -> Matrix:
    """An SVG ``transform`` attribute as one matrix (translate, scale, rotate and matrix; others are refused)."""
    result = IDENTITY
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", text or ""):
        v = [float(n) for n in re.findall(_NUMBER, args)]
        if name == "translate" and v:
            m: Matrix = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0)
        elif name == "scale" and v:
            m = (v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0)
        elif name == "rotate" and v:
            a = math.radians(v[0])
            m = (math.cos(a), math.sin(a), -math.sin(a), math.cos(a), 0, 0)
            if len(v) == 3:
                m = _times(_times((1, 0, 0, 1, v[1], v[2]), m), (1, 0, 0, 1, -v[1], -v[2]))
        elif name == "matrix" and len(v) == 6:
            m = tuple(v)  # type: ignore[assignment]
        else:
            raise Failure(f"the transform {name}({args}) is not read")
        result = _times(result, m)
    return result


def path_lines(d: str) -> tuple[list[list[tuple[float, float]]], int]:
    """A path's ``d`` as polylines (curves cut into ``CURVE_STEPS`` lines) and how many arcs were drawn straight."""
    tokens = _TOKEN.findall(d)
    lines: list[list[tuple[float, float]]] = []
    here, start, last_control, arcs = (0.0, 0.0), (0.0, 0.0), None, 0
    command, i = "", 0

    def take(n: int) -> list[float]:
        nonlocal i
        if i + n > len(tokens) or any(t.isalpha() for t in tokens[i:i + n]):
            raise Failure("a path's d ends a command short of its numbers")
        out = [float(t) for t in tokens[i:i + n]]
        i += n
        return out

    while i < len(tokens):
        if tokens[i].isalpha():
            command, i = tokens[i], i + 1
        elif not command:
            raise Failure("a path's d starts with a number, not a command")
        rel, kind = command.islower(), command.upper()
        ox, oy = here if rel else (0.0, 0.0)
        if kind == "Z":
            if lines and lines[-1]:
                lines[-1].append(start)
            here, last_control, command = start, None, ""
            continue
        if kind == "M":
            x, y = take(2)
            here = start = (ox + x, oy + y)
            lines.append([here])
            command = "l" if rel else "L"
            last_control = None
            continue
        if not lines:
            lines.append([here])
        if kind in "LHV":
            if kind == "L":
                x, y = take(2)
                point = (ox + x, oy + y)
            elif kind == "H":
                point = ((here[0] if rel else 0.0) + take(1)[0], here[1])
            else:
                point = (here[0], (here[1] if rel else 0.0) + take(1)[0])
            lines[-1].append(point)
            here, last_control = point, None
        elif kind in "CSQT":
            if kind == "C":
                v = take(6)
                c1, c2, end = (ox + v[0], oy + v[1]), (ox + v[2], oy + v[3]), (ox + v[4], oy + v[5])
            elif kind == "S":
                v = take(4)
                c1 = (2 * here[0] - last_control[0], 2 * here[1] - last_control[1]) if last_control else here
                c2, end = (ox + v[0], oy + v[1]), (ox + v[2], oy + v[3])
            elif kind == "Q":
                v = take(4)
                q, end = (ox + v[0], oy + v[1]), (ox + v[2], oy + v[3])
                c1 = (here[0] + 2 / 3 * (q[0] - here[0]), here[1] + 2 / 3 * (q[1] - here[1]))
                c2 = (end[0] + 2 / 3 * (q[0] - end[0]), end[1] + 2 / 3 * (q[1] - end[1]))
            else:
                v = take(2)
                q = (2 * here[0] - last_control[0], 2 * here[1] - last_control[1]) if last_control else here
                end = (ox + v[0], oy + v[1])
                c1 = (here[0] + 2 / 3 * (q[0] - here[0]), here[1] + 2 / 3 * (q[1] - here[1]))
                c2 = (end[0] + 2 / 3 * (q[0] - end[0]), end[1] + 2 / 3 * (q[1] - end[1]))
            for n in range(1, CURVE_STEPS + 1):
                t = n / CURVE_STEPS
                s = 1 - t
                lines[-1].append((s ** 3 * here[0] + 3 * s * s * t * c1[0] + 3 * s * t * t * c2[0] + t ** 3 * end[0],
                                  s ** 3 * here[1] + 3 * s * s * t * c1[1] + 3 * s * t * t * c2[1] + t ** 3 * end[1]))
            last_control = c2 if kind in "CS" else (q if kind in "QT" else None)
            here = end
        else:                                                # A: drawn as a straight line to its end
            v = take(7)
            here = (ox + v[5], oy + v[6])
            lines[-1].append(here)
            last_control, arcs = None, arcs + 1
    return [line for line in lines if len(line) > 1], arcs


def _ellipse(cx: float, cy: float, rx: float, ry: float) -> list[tuple[float, float]]:
    count = max(16, int(math.pi * (rx + ry) / 3))
    return [(cx + rx * math.cos(-math.pi / 2 + 2 * math.pi * n / count),
             cy + ry * math.sin(-math.pi / 2 + 2 * math.pi * n / count)) for n in range(count + 1)]


def _style(element: Any, key: str, inherited: str | None) -> str | None:
    found = re.search(rf"(?:^|;)\s*{key}\s*:\s*([^;]+)", element.get("style") or "")
    return (found.group(1).strip() if found else element.get(key)) or inherited


def shapes(svg: Path) -> tuple[Any, list[dict[str, Any]], int]:
    """The SVG's root and its drawn shapes, each ``{lines, colour, fill}`` in page px, in file order."""
    try:
        root = ElementTree.parse(svg).getroot()
    except (OSError, ElementTree.ParseError):
        raise Failure(f"{svg.name} is not an SVG file") from None
    found: list[dict[str, Any]] = []
    arcs = 0

    def walk(element: Any, matrix: Matrix, stroke: str | None, fill: str | None) -> None:
        nonlocal arcs
        matrix = _times(matrix, transform(element.get("transform")))
        stroke, fill = _style(element, "stroke", stroke), _style(element, "fill", fill)
        tag = element.tag.rsplit("}", 1)[-1]
        number = lambda key: float(re.findall(_NUMBER, element.get(key) or "0")[0] if re.findall(_NUMBER, element.get(key) or "0") else 0)  # noqa: E731
        lines: list[list[tuple[float, float]]] = []
        if tag == "path":
            lines, bent = path_lines(element.get("d") or "")
            arcs += bent
        elif tag == "line":
            lines = [[(number("x1"), number("y1")), (number("x2"), number("y2"))]]
        elif tag in ("polyline", "polygon"):
            v = [float(n) for n in re.findall(_NUMBER, element.get("points") or "")]
            line = list(zip(v[0::2], v[1::2]))
            lines = [line + line[:1] if tag == "polygon" else line]
        elif tag == "rect":
            x, y, w, h = number("x"), number("y"), number("width"), number("height")
            lines = [[(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]]
        elif tag in ("circle", "ellipse"):
            rx = number("r") if tag == "circle" else number("rx")
            ry = number("r") if tag == "circle" else number("ry")
            lines = [_ellipse(number("cx"), number("cy"), rx, ry)]
        elif tag in ("defs", "clipPath", "mask", "symbol", "style", "title", "desc", "metadata"):
            return
        a, b, c, d, e, f = matrix
        lines = [[(a * x + c * y + e, b * x + d * y + f) for x, y in line] for line in lines if len(line) > 1]
        if lines:
            filled = fill not in ("none", "transparent") if tag not in ("line", "polyline") else fill not in (None, "none", "transparent")
            colour = stroke if stroke not in (None, "none", "transparent") else (fill if fill not in (None, "none") else "#000000")
            found.append({"lines": lines, "colour": colour, "fill": (fill or "#000000") if filled else None})
        for child in element:
            walk(child, matrix, stroke, fill)

    walk(root, IDENTITY, None, None)
    return root, found, arcs


def length(line: list[tuple[float, float]]) -> float:
    return sum(math.dist(p, q) for p, q in zip(line, line[1:]))


def pen_order(strokes: list[list[tuple[float, float]]]) -> list[tuple[int, bool]]:
    """``(index, reversed)`` for each stroke: from the top-left corner, always the nearest unvisited stroke end
    next, a stroke drawn backwards when its far end is nearer."""
    left, here, order = set(range(len(strokes))), (0.0, 0.0), []
    while left:
        best = min(left, key=lambda n: (min(math.dist(here, strokes[n][0]), math.dist(here, strokes[n][-1])), n))
        flip = math.dist(here, strokes[best][-1]) < math.dist(here, strokes[best][0])
        order.append((best, flip))
        here = strokes[best][0] if flip else strokes[best][-1]
        left.discard(best)
    return order


def roughen(line: list[tuple[float, float]], amount: float, rng: random.Random) -> list[tuple[float, float]]:
    """``line`` resampled every 4 px with each point pushed sideways by a smooth seeded wobble of at most
    ``amount`` px; the ends stay where they were."""
    total = length(line)
    if amount <= 0 or total < 8:
        return line
    count = max(2, int(total / 4))
    marks, walked, k, points = [n * total / count for n in range(count + 1)], 0.0, 0, []
    for p, q in zip(line, line[1:]):
        segment = math.dist(p, q)
        while k < len(marks) and marks[k] <= walked + segment + 1e-9:
            t = 0.0 if segment == 0 else (marks[k] - walked) / segment
            points.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
            k += 1
        walked += segment
    raw = [rng.uniform(-1, 1) for _ in points]
    smooth = [sum(raw[max(0, n - 3):n + 4]) / len(raw[max(0, n - 3):n + 4]) for n in range(len(raw))]
    top = max(1e-9, max(abs(v) for v in smooth))
    out = [points[0]]
    for n in range(1, len(points) - 1):
        (x0, y0), (x1, y1) = points[n - 1], points[n + 1]
        nx, ny, size = y0 - y1, x1 - x0, math.hypot(y0 - y1, x1 - x0) or 1.0
        push = amount * smooth[n] / top
        out.append((points[n][0] + push * nx / size, points[n][1] + push * ny / size))
    return out + [points[-1]]


def _d(line: list[tuple[float, float]]) -> str:
    return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in line)


def _paint(value: str | None) -> str:
    return value if value and _COLOUR.fullmatch(value.strip()) else "#000000"


def strokes(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/strokes.svg`` (draws itself on) and ``out/strokes.json`` from ``params.svg``."""
    _only(params, {"svg", "order", "rough", "width", "speed", "gap", "seed"})
    source = Path(str(params.get("svg") or ""))
    order_by, rough = params.get("order", "pen"), float(params.get("rough", 0))
    width, speed, gap = float(params.get("width", 3)), float(params.get("speed", 600)), float(params.get("gap", 0.05))
    rng = random.Random(int(params.get("seed", 0)))
    root, found, arcs = shapes(source)
    flat = [(shape_index, line) for shape_index, shape in enumerate(found) for line in shape["lines"]]
    if not flat:
        raise Failure(f"{source.name} draws no path, line, polyline, polygon, rect, circle or ellipse")
    sequence = pen_order([line for _, line in flat]) if order_by == "pen" else [(n, False) for n in range(len(flat))]
    clock, drawn, rows = 0.0, [], []
    finished: dict[int, float] = {}
    for place, (index, flip) in enumerate(sequence):
        shape_index, line = flat[index]
        line = roughen(line[::-1] if flip else line, rough, rng)
        seconds = max(0.05, length(line) / speed)
        colour = _paint(found[shape_index]["colour"])
        drawn.append(f'<path d="{_d(line)}" pathLength="1" fill="none" stroke="{colour}" stroke-width="{width:g}" '
                     f'stroke-linecap="round" stroke-linejoin="round" style="stroke-dasharray:1;stroke-dashoffset:1;'
                     f'animation:draw {seconds:.3f}s linear {clock:.3f}s forwards"/>')
        rows.append({"order": place + 1, "source": index + 1, "reversed": flip, "length_px": round(length(line), 2),
                     "start_s": round(clock, 3), "seconds": round(seconds, 3)})
        clock += seconds
        finished[shape_index] = clock
        clock += gap
    fills = []
    for shape_index, at in sorted(finished.items(), key=lambda item: item[1]):
        shape = found[shape_index]
        if shape["fill"]:
            d = " ".join(_d(line) + " Z" for line in shape["lines"])
            fills.append(f'<path d="{d}" fill="{_paint(shape["fill"])}" stroke="none" style="opacity:0;'
                         f'animation:fill 0.25s linear {at:.3f}s forwards"/>')
    keep = {key: root.get(key) for key in ("width", "height", "viewBox") if root.get(key)}
    head = " ".join(f'{key}="{value}"' for key, value in keep.items() if re.fullmatch(r"[0-9a-z., %-]+", value))
    page = (f'<svg xmlns="http://www.w3.org/2000/svg" {head}><style>@keyframes draw{{to{{stroke-dashoffset:0}}}}'
            f"@keyframes fill{{to{{opacity:1}}}}</style>{''.join(fills)}{''.join(drawn)}</svg>\n")
    OUT.mkdir(exist_ok=True)
    (OUT / "strokes.svg").write_text(page)
    total = round(clock - gap, 3)
    _json("strokes.json", {"op": "svg.strokes", "order": order_by, "strokes": rows, "seconds": total,
                           "rough_px": rough, "arcs_drawn_straight": arcs,
                           "read": "strokes are listed in drawing order; a filled shape fades in as its last stroke ends"})
    return {"strokes": len(rows), "seconds": total, "arcs_drawn_straight": arcs}


# -- video.steady_style -----------------------------------------------------------------------------------------

def block_motion(np: Any, before: Any, now: Any, block: int, search: int) -> tuple[Any, Any, Any]:
    """For each ``block``-px square of ``now``, the move back to where it best sits in ``before`` (rows, columns)
    and the mean absolute difference there; the smallest move wins a tie."""
    height, width = now.shape
    tall, wide = height // block * block, width // block * block
    padded = np.pad(before, search, mode="edge")
    best = np.full((tall // block, wide // block), np.inf)
    rows = np.zeros(best.shape, dtype=np.int64)
    columns = np.zeros(best.shape, dtype=np.int64)
    here = now[:tall, :wide]
    moves = sorted(((dy, dx) for dy in range(-search, search + 1) for dx in range(-search, search + 1)),
                   key=lambda m: (m[0] * m[0] + m[1] * m[1], m))
    for dy, dx in moves:
        there = padded[search + dy:search + dy + tall, search + dx:search + dx + wide]
        cost = np.abs(here - there).reshape(tall // block, block, wide // block, block).mean(axis=(1, 3))
        better = cost < best
        best[better], rows[better], columns[better] = cost[better], dy, dx
    return rows, columns, best


def _per_pixel(np: Any, grid: Any, block: int, shape: tuple[int, int]) -> Any:
    big = np.repeat(np.repeat(grid, block, axis=0), block, axis=1)
    return np.pad(big, ((0, shape[0] - big.shape[0]), (0, shape[1] - big.shape[1])), mode="edge")


def steady(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/frames/0001.png`` and on, and ``out/steady.json``: ``params.styled`` carried along ``params.source``."""
    np, Image = _tools()
    _only(params, {"source", "styled", "strength", "block", "search", "tolerance", "cut"})
    source, styled = list(params.get("source") or []), list(params.get("styled") or [])
    if not 2 <= len(source) <= FRAMES_MAX or len(styled) != len(source):
        raise Refusal(f"params.source and params.styled list the same number of pictures, 2 to {FRAMES_MAX}")
    strength, block, search = float(params.get("strength", 0.8)), int(params.get("block", 8)), int(params.get("search", 6))
    tolerance, cut = float(params.get("tolerance", 12)), float(params.get("cut", 30))
    plain = _pictures(source, "RGB")
    painted = [art.astype(np.float32) for art in _pictures(styled, "RGBA")]
    if plain[0].shape[:2] != painted[0].shape[:2]:
        raise Failure(f"{styled[0]} is not one size with {source[0]}")
    weights = np.array(LUMA, dtype=np.float32)
    greys = [art.astype(np.float32) @ weights for art in plain]
    done, resets, kept, before, after = [painted[0]], [], [], [], []
    shape = greys[0].shape
    for index in range(1, len(greys)):
        rows, columns, error = block_motion(np, greys[index - 1], greys[index], block, search)
        yy, xx = np.mgrid[0:shape[0], 0:shape[1]]
        sy = np.clip(yy + _per_pixel(np, rows, block, shape), 0, shape[0] - 1)
        sx = np.clip(xx + _per_pixel(np, columns, block, shape), 0, shape[1] - 1)
        if float(error.mean()) > cut:                        # a new shot: nothing to carry
            done.append(painted[index])
            resets.append(index + 1)
            kept.append(0.0)
            continue
        carried, fresh = done[-1][sy, sx], painted[index]
        trusted = _per_pixel(np, error <= tolerance, block, shape)[:, :, None]
        out = np.where(trusted, strength * carried + (1 - strength) * fresh, fresh)
        out[:, :, 3] = fresh[:, :, 3]
        before.append(float(np.abs(painted[index - 1][sy, sx, :3] - fresh[:, :, :3]).mean()))
        after.append(float(np.abs(carried[:, :, :3] - out[:, :, :3]).mean()))
        kept.append(round(float(trusted.mean()), 4))
        done.append(out)
    _write_frames(np, Image, [np.clip(np.round(art), 0, 255).astype(np.uint8) for art in done])
    mean = lambda values: round(sum(values) / len(values), 3) if values else None  # noqa: E731
    _json("steady.json", {"op": "video.steady_style", "frames": len(done), "strength": strength, "block": block,
                          "search": search, "resets": resets, "carried_share": kept,
                          "flicker_before": mean(before), "flicker_after": mean(after),
                          "read": "flicker is the mean change of a pixel between frames once the motion is followed, "
                                  "0 to 255; resets are frames, counted from 1, where a new shot began"})
    return {"frames": len(done), "resets": len(resets), "flicker_before": mean(before), "flicker_after": mean(after)}


# -- image.ink_flow ---------------------------------------------------------------------------------------------

def _colour(np: Any, text: str) -> Any:
    return np.array([int(text[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32)


def _sample(np: Any, field: Any, xs: Any, ys: Any) -> Any:
    """``field`` read at fractional places, bilinear, edges held."""
    height, width = field.shape
    xs, ys = np.clip(xs, 0, width - 1), np.clip(ys, 0, height - 1)
    x0 = np.minimum(np.floor(xs).astype(np.int64), width - 2)
    y0 = np.minimum(np.floor(ys).astype(np.int64), height - 2)
    fx, fy = xs - x0, ys - y0
    top = field[y0, x0] * (1 - fx) + field[y0, x0 + 1] * fx
    low = field[y0 + 1, x0] * (1 - fx) + field[y0 + 1, x0 + 1] * fx
    return top * (1 - fy) + low * fy


def divergence(np: Any, u: Any, v: Any) -> Any:
    return (np.roll(u, -1, 1) - np.roll(u, 1, 1) + np.roll(v, -1, 0) - np.roll(v, 1, 0)) / 2


def project(np: Any, u: Any, v: Any, rounds: int = 40) -> tuple[Any, Any]:
    """The velocity with its divergence removed (a Jacobi pressure solve), so the water neither gains nor loses."""
    div, pressure = divergence(np, u, v), np.zeros_like(u)
    for _ in range(rounds):
        pressure = (np.roll(pressure, 2, 0) + np.roll(pressure, -2, 0) + np.roll(pressure, 2, 1)
                    + np.roll(pressure, -2, 1) - 4 * div) / 4      # the stencil the central differences imply
    return (u - (np.roll(pressure, -1, 1) - np.roll(pressure, 1, 1)) / 2,
            v - (np.roll(pressure, -1, 0) - np.roll(pressure, 1, 0)) / 2)


def ink(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/frames/0001.png`` and on, and ``out/ink.json``: drops of ink sinking and curling in still water."""
    np, Image = _tools()
    _only(params, {"width", "height", "frames", "drops", "colours", "sink", "swirl", "seed"})
    width, height = int(params.get("width", 256)), int(params.get("height", 256))
    count, drops = int(params.get("frames", 48)), int(params.get("drops", 3))
    colours = list(params.get("colours") or ["#f4efe4", "#1d2b53"])
    sink, swirl = float(params.get("sink", 1.0)), float(params.get("swirl", 1.0))
    rng = np.random.default_rng(int(params.get("seed", 0)))
    paper, inks = _colour(np, colours[0]), [_colour(np, c) for c in colours[1:]]
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    dye = [np.zeros((height, width), np.float32) for _ in inks]
    u = np.zeros((height, width), np.float32)
    v = np.zeros((height, width), np.float32)
    scale = min(width, height)
    for n in range(drops):
        cx, cy = rng.uniform(0.2, 0.8) * width, rng.uniform(0.1, 0.35) * height
        blob = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * (0.03 * scale) ** 2))
        dye[n % len(inks)] += blob
        u += swirl * 0.02 * scale * rng.normal() * blob
    dt, frames, mass = 1.0, [], []
    for _ in range(count):
        for _ in range(2):
            v += dt * sink * 0.004 * scale * sum(dye) / max(1, len(dye))     # ink is heavier than water
            u += dt * swirl * 0.002 * scale * np.sin(yy / scale * 12) * sum(dye)
            u, v = project(np, *(_sample(np, f, xx - dt * u, yy - dt * v) for f in (u, v)))
            dye = [_sample(np, d, xx - dt * u, yy - dt * v) for d in dye]
        cover = [1 - np.exp(-2.5 * d) for d in dye]
        art = np.broadcast_to(paper, (height, width, 3)).astype(np.float32)
        for share, colour in zip(cover, inks):
            art = art * (1 - share[..., None]) + colour * share[..., None]
        frames.append(np.clip(np.round(art), 0, 255).astype(np.uint8))
        mass.append(round(float(sum(d.sum() for d in dye)), 2))
    _write_frames(np, Image, frames)
    _json("ink.json", {"op": "image.ink_flow", "frames": count, "size": [width, height], "drops": drops,
                       "ink_mass": mass, "max_divergence": round(float(np.abs(divergence(np, u, v)).max()), 5),
                       "basis": "Stam's stable fluids: semi-Lagrangian advection and a pressure projection on a "
                                "wrapping grid; ink is carried by the water and pulls it down"})
    return {"frames": count, "drops": drops}


# -- image.anime_fx ---------------------------------------------------------------------------------------------

FX_KINDS = ("speed_lines", "focus_lines", "impact", "sparkle")


def _focus(np: Any, rng: Any, xx: Any, yy: Any, density: int) -> Any:
    """Radial concentration lines: wedges from the edge that thin to nothing at a clear centre."""
    height, width = xx.shape
    dx, dy = xx - width / 2, yy - height / 2
    radius, turn = np.hypot(dx / (width / 2), dy / (height / 2)), np.arctan2(dy, dx)
    inner = rng.uniform(0.45, 0.6)
    ink = np.zeros(xx.shape, bool)
    for angle, half in zip(rng.uniform(-np.pi, np.pi, density), rng.uniform(0.004, 0.02, density)):
        gap = np.abs((turn - angle + np.pi) % (2 * np.pi) - np.pi)
        ink |= (radius > inner) & (gap < half * (radius - inner) / (1.5 - inner))
    return ink


def fx(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/frames/0001.png`` and on (transparent where nothing is drawn), and ``out/fx.json``."""
    np, Image = _tools()
    _only(params, {"kind", "width", "height", "frames", "hold", "angle", "colours", "density", "seed"})
    kind = params.get("kind")
    if kind not in FX_KINDS:
        raise Refusal(f"params.kind is one of {', '.join(FX_KINDS)}")
    width, height = int(params.get("width", 1920)), int(params.get("height", 1080))
    count, hold = int(params.get("frames", 12)), int(params.get("hold", 2))
    colours = list(params.get("colours") or ["#000000", "#ffffff"])
    ink_c, paper_c = _colour(np, colours[0]), _colour(np, colours[1] if len(colours) > 1 else "#ffffff")
    density, seed = int(params.get("density", 60)), int(params.get("seed", 0))
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    angle = np.radians(float(params.get("angle", 0)))
    along, across = xx * np.cos(angle) + yy * np.sin(angle), -xx * np.sin(angle) + yy * np.cos(angle)
    span = float(np.hypot(width, height))
    lines = np.random.default_rng(seed)
    streaks = [(lines.uniform(across.min(), across.max()), lines.uniform(-span, span), lines.uniform(0.15, 0.5) * span,
                lines.uniform(0.6, 2.5)) for _ in range(density)]
    frames = []
    for index in range(count):
        step = index // hold
        rng = np.random.default_rng(seed * 1000 + step)
        alpha = np.zeros((height, width), np.float32)
        colour = np.broadcast_to(ink_c, (height, width, 3)).copy()
        if kind == "speed_lines":
            shift = step * 0.08 * span
            for place, start, length, thick in streaks:
                head = (start + shift) % (2 * span) - span
                t = (along - head) / length
                taper = thick * np.clip(np.minimum(t, 1 - t) * 4, 0, 1)
                alpha = np.maximum(alpha, ((t >= 0) & (t <= 1) & (np.abs(across - place) < taper)).astype(np.float32))
        elif kind == "focus_lines":
            alpha = _focus(np, rng, xx, yy, density).astype(np.float32)
        elif kind == "impact":
            dark = step % 2 == 0
            lines_drawn = _focus(np, rng, xx, yy, density)
            back, front = (ink_c, paper_c) if dark else (paper_c, ink_c)
            colour = np.where(lines_drawn[..., None], front, back)
            alpha[:] = 1.0
        else:
            stars = np.random.default_rng(seed)
            for _ in range(max(1, density // 10)):
                cx, cy = stars.uniform(0, width), stars.uniform(0, height)
                born, life = stars.integers(0, max(1, count)), stars.integers(4, 12)
                age = (index - born) % (count + life)
                if age >= life:
                    continue
                size = 0.03 * min(width, height) * np.sin(np.pi * (age + 0.5) / life)
                shape = np.sqrt(np.abs(xx - cx)) + np.sqrt(np.abs(yy - cy))
                alpha = np.maximum(alpha, (shape < np.sqrt(max(size, 1e-6))).astype(np.float32))
        frames.append(np.dstack([colour, alpha * 255]).astype(np.uint8))
    _write_frames(np, Image, frames)
    _json("fx.json", {"op": "image.anime_fx", "kind": kind, "frames": count, "hold": hold, "size": [width, height],
                      "ink_share": [round(float((f[:, :, 3] > 0).mean()), 4) for f in frames],
                      "read": "transparent where nothing is drawn, except impact frames, which fill the picture"})
    return {"frames": count, "kind": kind}
