"""``svg.morph``: flatten SVG drawings to plain polygons and morph one drawing into another, on CPU.

A flat-vector explainer or logo sting moves shapes into other shapes: a circle that becomes a pin, a word mark that
grows out of a blob. This module reads one or two SVG files (``from``, ``to``) with the Python standard library and
NumPy only:

- **Flatten.** Every ``path`` (all commands, arcs included), ``rect`` (with ``rx``/``ry``), ``circle``, ``ellipse``,
  ``polygon``, ``polyline`` and ``line`` with a fill becomes straight-edged rings in the root's user units, with every
  group and element ``transform`` applied and the fill colour and opacity resolved (attribute, ``style`` or inherited).
  ``out/flat_from.svg`` (and ``out/flat_to.svg``) hold the result: one ``path`` of ``M``/``L``/``Z`` a shape, fill rule
  even-odd, which any tool that cannot read curves, arcs or transforms draws the same. A shape with no fill (a stroke
  only) is left out and counted in the report: outline strokes in the drawing tool first.
- **Morph.** Shapes pair by order of area (largest with largest); each ring is resampled to ``points`` points by arc
  length, turned to the same winding, and started where the two rings lie closest (the cyclic shift with the least
  summed squared distance), so a shape does not twist on its way. A shape with no partner shrinks to its centre or
  grows from it. ``ease`` is ``smooth`` (default: slow in and out) or ``linear``. Colour and opacity blend in sRGB.
  Each frame is ``out/morph/NNNN.svg``; with FFmpeg on the image the frames are also drawn (Pillow, 2x supersampled,
  even-odd) and encoded as ``out/morph.mp4`` at ``fps``.

``out/report.json`` lists each side's shapes (rings, points, fill, area), the pairs and the frames. The same inputs
give the same files.
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Mapping

import numpy as np

OUT = Path("out")
PARAMS = {"from", "to", "frames", "fps", "points", "ease", "width", "background"}
MOST_SHAPES = 400
MOST_BYTES = 8 * 1024 * 1024
NAMED = {"black": (0, 0, 0), "white": (255, 255, 255), "red": (255, 0, 0), "green": (0, 128, 0),
         "blue": (0, 0, 255), "yellow": (255, 255, 0), "gray": (128, 128, 128), "grey": (128, 128, 128),
         "orange": (255, 165, 0), "purple": (128, 0, 128)}
NUMBER = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")


class Absent(Exception):
    """The image lacks what the call needs."""


class Refusal(Exception):
    """The call cannot be served as asked."""


class Failure(Exception):
    """An input gave no answer worth using."""


def _tag(el: ET.Element) -> str:
    return el.tag.rsplit("}", 1)[-1]


def colour(text: str | None) -> tuple[int, int, int] | None:
    """An SVG paint as RGB, None for ``none``; an unknown paint (a gradient) reads as mid grey."""
    if text is None:
        return None
    t = text.strip().lower()
    if t in ("none", "transparent"):
        return None
    if m := re.fullmatch(r"#([0-9a-f]{3})", t):
        return tuple(int(c * 2, 16) for c in m.group(1))
    if m := re.fullmatch(r"#([0-9a-f]{6})", t):
        return tuple(int(m.group(1)[i:i + 2], 16) for i in (0, 2, 4))
    if m := re.fullmatch(r"rgb\(([^)]*)\)", t):
        parts = [p.strip() for p in m.group(1).split(",")]
        return tuple(int(round(float(p[:-1]) * 2.55)) if p.endswith("%") else int(float(p)) for p in parts[:3])
    return NAMED.get(t, (128, 128, 128))


def transform(text: str | None) -> np.ndarray:
    """An SVG ``transform`` list as one 3 x 3 matrix."""
    m = np.eye(3)
    for name, args in re.findall(r"(matrix|translate|scale|rotate|skewX|skewY)\s*\(([^)]*)\)", text or ""):
        v = [float(x) for x in NUMBER.findall(args)]
        if name == "matrix" and len(v) == 6:
            t = np.array([[v[0], v[2], v[4]], [v[1], v[3], v[5]], [0, 0, 1]])
        elif name == "translate":
            t = np.array([[1, 0, v[0]], [0, 1, v[1] if len(v) > 1 else 0], [0, 0, 1]])
        elif name == "scale":
            t = np.diag([v[0], v[1] if len(v) > 1 else v[0], 1.0])
        elif name == "rotate":
            a = math.radians(v[0])
            r = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
            if len(v) == 3:
                r = np.array([[1, 0, v[1]], [0, 1, v[2]], [0, 0, 1]]) @ r @ np.array([[1, 0, -v[1]], [0, 1, -v[2]], [0, 0, 1]])
            t = r
        elif name == "skewX":
            t = np.array([[1, math.tan(math.radians(v[0])), 0], [0, 1, 0], [0, 0, 1]])
        elif name == "skewY":
            t = np.array([[1, 0, 0], [math.tan(math.radians(v[0])), 1, 0], [0, 0, 1]])
        else:
            raise Refusal(f"transform {name}({args[:40]}) has the wrong number of values")
        m = m @ t
    return m


def _arc(p0, rx, ry, phi, large, sweep, p1, steps=24):
    """Points along an SVG elliptical arc (endpoint form, SVG 1.1 appendix F.6), the start left out."""
    if rx == 0 or ry == 0 or np.allclose(p0, p1):
        return [p1]
    rx, ry = abs(rx), abs(ry)
    c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    dx, dy = (p0[0] - p1[0]) / 2, (p0[1] - p1[1]) / 2
    x1, y1 = c * dx + s * dy, -s * dx + c * dy
    lam = x1 * x1 / (rx * rx) + y1 * y1 / (ry * ry)
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = rx * rx * ry * ry - rx * rx * y1 * y1 - ry * ry * x1 * x1
    k = math.sqrt(max(0.0, num / (rx * rx * y1 * y1 + ry * ry * x1 * x1)))
    k = -k if large == sweep else k
    cx1, cy1 = k * rx * y1 / ry, -k * ry * x1 / rx
    cx, cy = c * cx1 - s * cy1 + (p0[0] + p1[0]) / 2, s * cx1 + c * cy1 + (p0[1] + p1[1]) / 2
    a0 = math.atan2((y1 - cy1) / ry, (x1 - cx1) / rx)
    a1 = math.atan2((-y1 - cy1) / ry, (-x1 - cx1) / rx)
    da = a1 - a0
    if sweep and da < 0:
        da += 2 * math.pi
    elif not sweep and da > 0:
        da -= 2 * math.pi
    out = []
    for i in range(1, steps + 1):
        a = a0 + da * i / steps
        ex, ey = rx * math.cos(a), ry * math.sin(a)
        out.append((c * ex - s * ey + cx, s * ex + c * ey + cy))
    return out


def path_rings(d: str, steps: int = 16) -> list[np.ndarray]:
    """An SVG path's ``d`` as rings of points (every subpath closed), curves cut into ``steps`` segments."""
    tokens = re.findall(r"[MmLlHhVvCcSsQqTtAaZz]|" + NUMBER.pattern, d)
    rings, ring, i = [], [], 0
    cur, start, last_ctrl, cmd, last_kind = np.zeros(2), np.zeros(2), None, None, None

    def nums(n):
        nonlocal i
        vals = tokens[i:i + n]
        if len(vals) < n or any(v.isalpha() for v in vals):
            raise Refusal("a path's numbers end before its command does")
        i += n
        return [float(v) for v in vals]

    def flush():
        if len(ring) >= 3:
            rings.append(np.array(ring, float))

    while i < len(tokens):
        if tokens[i].isalpha():
            cmd = tokens[i]
            i += 1
            if cmd in "Zz":
                flush()
                ring, cur, last_ctrl = [], start.copy(), None
                continue
        elif cmd is None:
            raise Refusal("a path starts with a number, not a command")
        rel = cmd.islower()
        base = cur if rel else np.zeros(2)
        c = cmd.upper()
        if c == "M":
            flush()
            cur = base + nums(2)
            start, ring, last_ctrl = cur.copy(), [tuple(cur)], None
            cmd = "l" if rel else "L"
            continue
        if c == "L":
            cur = base + nums(2)
            ring.append(tuple(cur))
            last_ctrl = None
        elif c in "HV":
            v = nums(1)[0]
            cur = cur.copy()
            k = 0 if c == "H" else 1
            cur[k] = (cur[k] + v) if rel else v
            ring.append(tuple(cur))
            last_ctrl = None
        elif c in "CS":
            if c == "C":
                v = nums(6)
                p1, p2, p3 = base + v[0:2], base + v[2:4], base + v[4:6]
            else:
                v = nums(4)
                p1 = cur * 2 - last_ctrl if last_ctrl is not None and last_kind == "C" else cur.copy()
                p2, p3 = base + v[0:2], base + v[2:4]
            for k in range(1, steps + 1):
                t = k / steps
                ring.append(tuple((1 - t) ** 3 * cur + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3))
            cur, last_ctrl, last_kind = p3, p2, "C"
            continue
        elif c in "QT":
            if c == "Q":
                v = nums(4)
                p1, p2 = base + v[0:2], base + v[2:4]
            else:
                v = nums(2)
                p1 = cur * 2 - last_ctrl if last_ctrl is not None and last_kind == "Q" else cur.copy()
                p2 = base + v[0:2]
            for k in range(1, steps + 1):
                t = k / steps
                ring.append(tuple((1 - t) ** 2 * cur + 2 * (1 - t) * t * p1 + t * t * p2))
            cur, last_ctrl, last_kind = p2, p1, "Q"
            continue
        elif c == "A":
            v = nums(7)
            end = base + v[5:7]
            ring += _arc(tuple(cur), v[0], v[1], v[2], bool(v[3]), bool(v[4]), tuple(end), steps + 8)
            cur, last_ctrl = end, None
        last_kind = None
    flush()
    return rings


def _num(el: ET.Element, key: str, default: float = 0.0) -> float:
    found = NUMBER.match((el.get(key) or "").strip())
    return float(found.group()) if found else default


def shape_rings(el: ET.Element) -> list[np.ndarray]:
    """One drawable element's rings in its own coordinates (no transform yet)."""
    tag = _tag(el)
    if tag == "path":
        return path_rings(el.get("d") or "")
    if tag in ("polygon", "polyline"):
        v = [float(x) for x in NUMBER.findall(el.get("points") or "")]
        pts = np.array(v[:len(v) // 2 * 2], float).reshape(-1, 2)
        return [pts] if len(pts) >= 3 else []
    if tag in ("circle", "ellipse"):
        cx, cy = _num(el, "cx"), _num(el, "cy")
        rx = _num(el, "r") if tag == "circle" else _num(el, "rx")
        ry = _num(el, "r") if tag == "circle" else _num(el, "ry")
        a = np.linspace(0, 2 * math.pi, 96, endpoint=False)
        return [np.stack([cx + rx * np.cos(a), cy + ry * np.sin(a)], 1)] if rx > 0 and ry > 0 else []
    if tag == "rect":
        x, y, w, h = _num(el, "x"), _num(el, "y"), _num(el, "width"), _num(el, "height")
        if w <= 0 or h <= 0:
            return []
        rx = min(_num(el, "rx", _num(el, "ry")), w / 2)
        ry = min(_num(el, "ry", rx), h / 2)
        if rx <= 0:
            return [np.array([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], float)]
        out = []
        for cx, cy, a0 in ((x + w - rx, y + ry, -90), (x + w - rx, y + h - ry, 0), (x + rx, y + h - ry, 90), (x + rx, y + ry, 180)):
            a = np.radians(np.linspace(a0, a0 + 90, 9))
            out += list(zip(cx + rx * np.cos(a), cy + ry * np.sin(a)))
        return [np.array(out, float)]
    return []


def _style(el: ET.Element, inherited: Mapping[str, str]) -> dict[str, str]:
    got = dict(inherited)
    for key in ("fill", "fill-opacity", "opacity"):
        if el.get(key) is not None:
            got[key] = el.get(key)
    for item in (el.get("style") or "").split(";"):
        if ":" in item:
            k, v = (s.strip() for s in item.split(":", 1))
            if k in ("fill", "fill-opacity", "opacity"):
                got[k] = v
    if "opacity" in got and el.get("opacity") is not None and "opacity" in inherited:
        got["opacity"] = str(float(inherited["opacity"]) * float(el.get("opacity")))
    return got


def read_svg(path: str) -> dict[str, Any]:
    """The drawing: its view box and every filled shape as ``{rings, fill, alpha}`` in root user units."""
    raw = Path(path).read_bytes()
    if len(raw) > MOST_BYTES:
        raise Refusal(f"{Path(path).name} is over {MOST_BYTES // 1048576} MB")
    if b"<!DOCTYPE" in raw or b"<!ENTITY" in raw:
        raise Refusal(f"{Path(path).name} declares a DOCTYPE or entities; save it as plain SVG")
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        raise Refusal(f"{Path(path).name} is not well-formed SVG: {exc}") from None
    if _tag(root) != "svg":
        raise Refusal(f"{Path(path).name} is not an SVG drawing")
    box = [float(x) for x in NUMBER.findall(root.get("viewBox") or "")]
    if len(box) != 4 or box[2] <= 0 or box[3] <= 0:
        box = [0.0, 0.0, _num(root, "width", 100.0) or 100.0, _num(root, "height", 100.0) or 100.0]
    shapes, strokes = [], 0

    def walk(el, m, style):
        nonlocal strokes
        tag = _tag(el)
        if tag in ("defs", "clipPath", "mask", "symbol", "metadata", "title", "desc", "style", "linearGradient",
                   "radialGradient", "pattern"):
            return
        m = m @ transform(el.get("transform"))
        style = _style(el, style)
        rings = shape_rings(el)
        if rings:
            fill = colour(style.get("fill", "black"))
            if fill is None:
                strokes += 1
            else:
                pts = [(np.hstack([r, np.ones((len(r), 1))]) @ m.T)[:, :2] for r in rings]
                alpha = float(style.get("fill-opacity", 1)) * float(style.get("opacity", 1))
                shapes.append({"rings": pts, "fill": fill, "alpha": max(0.0, min(1.0, alpha))})
                if len(shapes) > MOST_SHAPES:
                    raise Refusal(f"a drawing holds at most {MOST_SHAPES} filled shapes")
        for child in el:
            walk(child, m, style)

    walk(root, np.eye(3), {})
    if not shapes:
        raise Refusal(f"{Path(path).name} has no filled shape")
    return {"box": box, "shapes": shapes, "strokes_left_out": strokes}


def area(ring: np.ndarray) -> float:
    x, y = ring[:, 0], ring[:, 1]
    return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def resample(ring: np.ndarray, n: int) -> np.ndarray:
    """``n`` points evenly spaced by arc length around a closed ring, wound positive (shoelace area above zero)."""
    if area(ring) < 0:
        ring = ring[::-1]
    closed = np.vstack([ring, ring[:1]])
    seg = np.linalg.norm(np.diff(closed, axis=0), axis=1)
    run = np.concatenate([[0], np.cumsum(seg)])
    if run[-1] <= 0:
        return np.repeat(ring[:1], n, axis=0)
    at = np.linspace(0, run[-1], n, endpoint=False)
    return np.stack([np.interp(at, run, closed[:, 0]), np.interp(at, run, closed[:, 1])], 1)


def align(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """``b`` started at the cyclic shift that lies closest to ``a`` (least summed squared distance)."""
    n = len(a)
    cost = [float(np.sum((a - np.roll(b, -k, axis=0)) ** 2)) for k in range(n)]
    return np.roll(b, -int(np.argmin(cost)), axis=0)


def pair_up(src: list[dict], dst: list[dict], n: int) -> list[dict]:
    """Shape pairs by area order: each a list of ring pairs (N x 2 each) and both fills; a missing side collapses to
    the other's centre."""
    big = lambda s: -sum(abs(area(r)) for r in s["rings"])  # noqa: E731
    src, dst = sorted(src, key=big), sorted(dst, key=big)
    out = []
    for k in range(max(len(src), len(dst))):
        a, b = (src[k] if k < len(src) else None), (dst[k] if k < len(dst) else None)
        ref = a or b
        centre = np.concatenate(ref["rings"]).mean(axis=0)
        rings = []
        for j in range(max(len(a["rings"]) if a else 0, len(b["rings"]) if b else 0)):
            ra = resample(a["rings"][j], n) if a and j < len(a["rings"]) else None
            rb = resample(b["rings"][j], n) if b and j < len(b["rings"]) else None
            ra = np.repeat(centre[None], n, 0) if ra is None else ra
            rb = np.repeat(centre[None], n, 0) if rb is None else rb
            rings.append((ra, align(ra, rb)))
        fa = (a or b)["fill"], (a["alpha"] if a else 0.0)
        fb = (b or a)["fill"], (b["alpha"] if b else 0.0)
        out.append({"rings": rings, "from": fa, "to": fb})
    return out


def frame_shapes(pairs: list[dict], t: float) -> list[dict]:
    shapes = []
    for p in pairs:
        fill = tuple(int(round(x + (y - x) * t)) for x, y in zip(p["from"][0], p["to"][0]))
        alpha = p["from"][1] + (p["to"][1] - p["from"][1]) * t
        shapes.append({"rings": [ra + (rb - ra) * t for ra, rb in p["rings"]], "fill": fill, "alpha": alpha})
    return shapes


def svg_text(box: list[float], shapes: list[dict]) -> str:
    """Flat SVG: one even-odd path of straight segments a shape, in the drawing's own view box."""
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box[0]:g} {box[1]:g} {box[2]:g} {box[3]:g}">']
    for s in shapes:
        d = " ".join("M" + " L".join(f"{x:.3f},{y:.3f}" for x, y in r) + " Z" for r in s["rings"])
        lines.append(f'<path fill="#{s["fill"][0]:02x}{s["fill"][1]:02x}{s["fill"][2]:02x}" '
                     f'fill-opacity="{s["alpha"]:.4g}" fill-rule="evenodd" d="{d}"/>')
    return "\n".join(lines + ["</svg>", ""])


def draw(box: list[float], shapes: list[dict], width: int, height: int, background: tuple[int, int, int]) -> bytes:
    """RGB bytes of one frame: each shape even-odd filled at 2x and scaled down, alpha over the background."""
    from PIL import Image, ImageChops, ImageDraw  # noqa: PLC0415

    big = (width * 2, height * 2)
    sx, sy = big[0] / box[2], big[1] / box[3]
    canvas = Image.new("RGB", big, background)
    for s in shapes:
        mask = Image.new("L", big, 0)
        for r in s["rings"]:
            ring = Image.new("L", big, 0)
            ImageDraw.Draw(ring).polygon([((x - box[0]) * sx, (y - box[1]) * sy) for x, y in r], fill=255)
            mask = ImageChops.logical_xor(mask.convert("1"), ring.convert("1")).convert("L")
        mask = mask.point(lambda v, a=s["alpha"]: int(v * a))
        canvas.paste(Image.new("RGB", big, s["fill"]), (0, 0), mask)
    return canvas.resize((width, height), Image.Resampling.LANCZOS).tobytes()


def morph(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """Flatten ``from`` (and ``to``) and, with ``to``, morph one into the other (module docstring); ``tools`` names
    the image's programs (``ffmpeg`` encodes the frames). Returns the report."""
    p = params
    if unknown := sorted(set(p) - PARAMS):
        raise Refusal(f"svg.morph takes no param {unknown[0]}")
    one = read_svg(p["from"])
    OUT.mkdir(exist_ok=True)
    (OUT / "flat_from.svg").write_text(svg_text(one["box"], one["shapes"]))
    report: dict[str, Any] = {"op": "svg.morph", "from": {"shapes": len(one["shapes"]),
                                                          "strokes_left_out": one["strokes_left_out"]},
                              "outputs": ["flat_from.svg", "report.json"]}
    if p.get("to"):
        two = read_svg(p["to"])
        (OUT / "flat_to.svg").write_text(svg_text(two["box"], two["shapes"]))
        n, frames = int(p.get("points", 400)), int(p.get("frames", 24))
        pairs = pair_up(one["shapes"], two["shapes"], n)
        box = one["box"]
        (OUT / "morph").mkdir(exist_ok=True)
        width = int(p.get("width", 1080)) // 2 * 2
        height = max(2, int(round(width * box[3] / box[2])) // 2 * 2)
        given = str(p.get("background", "ffffff"))
        bg = colour("#" + given if re.fullmatch(r"[0-9a-fA-F]{6}", given) else given) or (255, 255, 255)
        ffmpeg, video = tools.get("ffmpeg"), None
        proc = None
        if ffmpeg:
            encoders = subprocess.run([ffmpeg, "-hide_banner", "-encoders"], stdin=subprocess.DEVNULL,
                                      capture_output=True, text=True).stdout
            if " libx264 " in encoders:
                video = OUT / "morph.mp4"
                encode = ["-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p"]
            elif " libvpx-vp9 " in encoders:
                video = OUT / "morph.webm"
                encode = ["-c:v", "libvpx-vp9", "-deadline", "good", "-cpu-used", "2", "-row-mt", "1", "-crf", "24",
                          "-b:v", "0", "-pix_fmt", "yuv420p"]
            else:
                raise Absent("this image carries neither a libx264 nor a libvpx-vp9 encoder")
            proc = subprocess.Popen([ffmpeg, "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                     "-s", f"{width}x{height}", "-r", f"{float(p.get('fps', 24)):g}", "-i", "-",
                                     *encode, str(video)],
                                    stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        for f in range(frames):
            u = f / (frames - 1)
            t = u if p.get("ease") == "linear" else u * u * (3 - 2 * u)
            shapes = frame_shapes(pairs, t)
            (OUT / "morph" / f"{f:04d}.svg").write_text(svg_text(box, shapes))
            if proc is not None:
                proc.stdin.write(draw(box, shapes, width, height, bg))
        if proc is not None:
            proc.stdin.close()
            err = proc.stderr.read().decode("utf-8", "replace")
            if proc.wait() != 0:
                raise Failure(f"FFmpeg could not encode the frames: {err.strip()[-240:]}")
        report |= {"to": {"shapes": len(two["shapes"]), "strokes_left_out": two["strokes_left_out"]},
                   "pairs": len(pairs), "points": n, "frames": frames, "size": [width, height],
                   "outputs": ["flat_from.svg", "flat_to.svg", "morph/", *([video.name] if video else []), "report.json"]}
    (OUT / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return report
