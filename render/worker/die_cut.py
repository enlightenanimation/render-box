"""``image.die_cut``: a sticker's die-cut rim and cut line, fitted and encoded under a platform's size and file limits.

A sticker is a cut-out on a transparent ground with a solid border around it (the rim), which hides a rough cut and
lifts the sticker off any chat background; printed, the same outline is the line the die cuts. Messaging platforms
then hold each file to a pixel size and a byte limit. This file does all three with numpy and Pillow, no weights.

**Rim.** The picture's alpha (``ALPHA_SOLID`` and above counts as the subject) is grown by a disc of ``rim`` px at the
output size (default ``DEFAULT_RIM``): every pixel within ``rim`` of the subject joins the rim, so the border is the
same width all round, with round outer corners. It is painted ``rim_colour`` (``white`` default, ``black``), under the
subject, with a one-pixel soft edge; ``shadow`` adds a soft grey drop shadow under the rim. Holes smaller than the rim
close; a part farther than twice the rim from the rest stays a separate piece, and the report counts the pieces (a
die cut wants one).

**Cut line.** ``out/cut.svg`` holds the outer edge of each piece of the rim as a closed path, in the output's pixels
(viewBox the canvas), traced from the grown mask and simplified to within ``CUT_TOLERANCE`` px. Printing it as a
sticker sheet takes this path as the die line.

**Platforms.** ``platform`` sets the canvas and the limits: ``telegram`` (a static sticker: one side exactly 512 px,
the other at most 512; PNG or WebP; at most 512 KB), ``whatsapp`` (512x512 WebP, at most 100 KB, the subject kept 16
px inside the edge), or ``custom`` with ``size`` (the longest side) and ``max_kb``. The subject and its rim are
fitted inside the canvas less the margin, keeping their shape. The file is written as ``format`` (``png`` or ``webp``;
WhatsApp takes WebP only): lossless first; over the limit, a PNG is reduced to 256 colours and a WebP steps its quality
down from ``WEBP_QUALITIES[0]`` to ``WEBP_QUALITIES[-1]``. The report says the bytes, the limit, the setting that
fitted and ``fits``; a file still over the limit is written and ``fits`` is false with the reason, never hidden.

**Animated.** ``frames`` (2 to ``MAX_FRAMES`` pictures, in order) instead of ``image`` writes one animated WebP at
``fps`` (default 15), looping. Every frame gets the same fit and the same rim, grown from the union of all frames'
subjects, so the outline does not shimmer from frame to frame and the cut line is one shape. The limit is
``ANIMATED_MAX_KB`` for WhatsApp (500 KB) or ``max_kb`` for custom; Telegram's animated stickers are WEBM or TGS files,
so ``telegram`` with ``frames`` is refused.

``tool_run.py`` loads this file beside itself in the graphics interpreter (numpy and Pillow).
"""
from __future__ import annotations

import io
import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

OUT = Path("out")
ALPHA_SOLID = 128
DEFAULT_RIM = 12
CUT_TOLERANCE = 0.75
MAX_SIDE_IN = 8192
WEBP_QUALITIES = (95, 90, 85, 80, 75, 70, 60, 50, 40)
PLATFORMS = {
    "telegram": {"size": 512, "square": False, "margin": 0, "max_kb": 512, "formats": ("png", "webp")},
    "whatsapp": {"size": 512, "square": True, "margin": 16, "max_kb": 100, "formats": ("webp",)},
}
COLOURS = {"white": (255, 255, 255), "black": (0, 0, 0)}
KNOWN = frozenset({"image", "frames", "fps", "rim", "rim_colour", "shadow", "platform", "size", "max_kb", "format"})
#: Animated stickers: WhatsApp's animated WebP limit (a vendor's page for its API; Telegram takes animated stickers
#: as WEBM or TGS, which this op does not write).
ANIMATED_MAX_KB = {"whatsapp": 500}
MAX_FRAMES = 90


class Absent(Exception):
    """The image lacks numpy or Pillow."""


class Refusal(Exception):
    """The call cannot be cut as asked."""


class Failure(Exception):
    """The input gave nothing to cut."""


def grow(mask: Any, radius: int, np: Any) -> Any:
    """``mask`` grown by a disc of ``radius`` px: every pixel within ``radius`` of a set pixel."""
    if radius <= 0:
        return mask.copy()
    h, w = mask.shape
    padded = np.zeros((h + 2 * radius, w + 2 * radius), bool)
    padded[radius:radius + h, radius:radius + w] = mask
    out = np.zeros_like(mask)
    for dy in range(-radius, radius + 1):
        span = int((radius * radius - dy * dy) ** 0.5)
        row = padded[radius + dy:radius + dy + h]
        for dx in range(-span, span + 1):
            out |= row[:, radius + dx:radius + dx + w]
    return out


def pieces(mask: Any, np: Any) -> list[Any]:
    """The 8-connected pieces of ``mask``, largest first, each as its own boolean mask."""
    h, w = mask.shape
    label = np.zeros((h, w), np.int32)
    found, current = [], 0
    ys, xs = np.nonzero(mask)
    for y0, x0 in zip(ys.tolist(), xs.tolist(), strict=False):
        if label[y0, x0]:
            continue
        current += 1
        stack, count = [(y0, x0)], 0
        label[y0, x0] = current
        while stack:
            y, x = stack.pop()
            count += 1
            for ny in (y - 1, y, y + 1):
                for nx in (x - 1, x, x + 1):
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not label[ny, nx]:
                        label[ny, nx] = current
                        stack.append((ny, nx))
        found.append((count, current))
    return [label == k for _, k in sorted(found, reverse=True)]


def trace(mask: Any) -> list[tuple[int, int]]:
    """The outer boundary of one piece as corner points of its pixel squares (a closed polygon, clockwise on screen).

    Every solid pixel side that faces an empty pixel is a directed edge with the solid on its right; chained end to
    start the edges make closed loops, and the loop enclosing the largest area is the outer edge (the others are
    holes)."""
    h, w = mask.shape
    padded = [[False] * (w + 2)] + [[False] + [bool(v) for v in row] + [False] for row in mask.tolist()] \
        + [[False] * (w + 2)]
    nexts: dict[tuple[int, int], list[tuple[int, int]]] = {}
    for y in range(h):
        row, up, down = padded[y + 1], padded[y], padded[y + 2]
        for x in range(w):
            if not row[x + 1]:
                continue
            if not up[x + 1]:
                nexts.setdefault((x, y), []).append((x + 1, y))
            if not row[x + 2]:
                nexts.setdefault((x + 1, y), []).append((x + 1, y + 1))
            if not down[x + 1]:
                nexts.setdefault((x + 1, y + 1), []).append((x, y + 1))
            if not row[x]:
                nexts.setdefault((x, y + 1), []).append((x, y))
    loops = []
    while nexts:
        start = min(nexts)
        loop, point = [start], start
        while True:
            ends = nexts[point]
            end = ends.pop()
            if not ends:
                del nexts[point]
            point = end
            if point == start:
                break
            loop.append(point)
        loops.append(loop)

    def area(loop: list[tuple[int, int]]) -> float:
        return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(loop, loop[1:] + loop[:1], strict=False))) / 2

    outer = max(loops, key=area)
    corners = [p for i, p in enumerate(outer) if not _straight(outer[i - 1], p, outer[(i + 1) % len(outer)])]
    return corners or outer


def _straight(a: tuple[int, int], b: tuple[int, int], c: tuple[int, int]) -> bool:
    return (b[0] - a[0]) * (c[1] - b[1]) == (b[1] - a[1]) * (c[0] - b[0])


def simplify(points: list[tuple[float, float]], tolerance: float) -> list[tuple[float, float]]:
    """Douglas-Peucker on a closed polygon: points within ``tolerance`` px of the kept line are dropped."""
    if len(points) < 4:
        return points

    def dp(seq: list[tuple[float, float]]) -> list[tuple[float, float]]:
        (x1, y1), (x2, y2) = seq[0], seq[-1]
        length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5 or 1e-9
        best, index = 0.0, 0
        for i in range(1, len(seq) - 1):
            x0, y0 = seq[i]
            d = abs((y2 - y1) * x0 - (x2 - x1) * y0 + x2 * y1 - y2 * x1) / length
            if d > best:
                best, index = d, i
        if best <= tolerance:
            return [seq[0], seq[-1]]
        return dp(seq[:index + 1])[:-1] + dp(seq[index:])

    far = max(range(len(points)), key=lambda i: (points[i][0] - points[0][0]) ** 2 + (points[i][1] - points[0][1]) ** 2)
    first = dp(points[:far + 1])
    second = dp(points[far:] + [points[0]])
    return first[:-1] + second[:-1]


def encode(image: Any, kind: str, limit: int | None, more: list[Any] | None = None, ms: int = 0) -> tuple[bytes, str]:
    """The file's bytes and the setting that made them: lossless first, then smaller until under ``limit``. ``more``
    are the frames after ``image`` of an animated WebP, each shown ``ms`` milliseconds."""
    def png(im: Any) -> bytes:
        buf = io.BytesIO()
        im.save(buf, "PNG", optimize=True)
        return buf.getvalue()

    def webp(im: Any, **kw: Any) -> bytes:
        buf = io.BytesIO()
        if more:
            kw.update(save_all=True, append_images=more, duration=ms, loop=0)
        im.save(buf, "WEBP", method=4, **kw)
        return buf.getvalue()

    if kind == "png":
        body = png(image)
        if limit is None or len(body) <= limit:
            return body, "lossless"
        return png(image.quantize(256, method=2)), "256 colours"
    body = webp(image, lossless=True)
    if limit is None or len(body) <= limit:
        return body, "lossless"
    for q in WEBP_QUALITIES:
        body = webp(image, quality=q, alpha_quality=100)
        if len(body) <= limit:
            return body, f"quality {q}"
    return body, f"quality {WEBP_QUALITIES[-1]}"


def cut(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/sticker.png`` (or ``.webp``), ``out/cut.svg`` and ``out/die_cut.json``."""
    try:
        import numpy as np  # noqa: PLC0415
        from PIL import Image, ImageFilter  # noqa: PLC0415
    except ImportError:
        raise Absent("this image lacks numpy or Pillow") from None
    unknown = sorted(set(params) - KNOWN)
    if unknown:
        raise Refusal(f"params.{unknown[0]} is not a setting of image.die_cut")
    platform = str(params.get("platform") or "telegram")
    if platform == "custom":
        if not params.get("size") or not params.get("max_kb"):
            raise Refusal("platform custom names params.size (the longest side in px) and params.max_kb")
        rules = {"size": int(params["size"]), "square": False, "margin": 0, "max_kb": int(params["max_kb"]),
                 "formats": ("png", "webp")}
    elif platform in PLATFORMS:
        rules = dict(PLATFORMS[platform])
        if params.get("size") or params.get("max_kb"):
            raise Refusal(f"params.size and params.max_kb are for platform custom; {platform} sets its own")
    else:
        raise Refusal(f"params.platform is one of {', '.join(PLATFORMS)} or custom")
    kind = str(params.get("format") or rules["formats"][-1])
    if kind not in rules["formats"]:
        raise Refusal(f"{platform} takes {' or '.join(rules['formats'])}: params.format {kind} is not one of them")
    rim = int(params.get("rim", DEFAULT_RIM))
    if not 0 <= rim <= 64:
        raise Refusal("params.rim is 0 to 64 px")
    colour_name = str(params.get("rim_colour") or "white")
    if colour_name not in COLOURS:
        raise Refusal(f"params.rim_colour is one of {', '.join(COLOURS)}")
    shadow = bool(params.get("shadow", False))
    frame_names = [str(n) for n in (params.get("frames") or [])]
    if bool(frame_names) == bool(params.get("image")):
        raise Refusal("name params.image (one sticker) or params.frames (an animated one), not both")
    if frame_names:
        if not 2 <= len(frame_names) <= MAX_FRAMES:
            raise Refusal(f"params.frames names 2 to {MAX_FRAMES} pictures")
        if platform == "telegram":
            raise Refusal("Telegram's animated stickers are WEBM or TGS files: this op writes its static stickers")
        if kind != "webp":
            raise Refusal("an animated sticker is written as an animated WebP: params.format webp")
        rules["max_kb"] = ANIMATED_MAX_KB.get(platform, rules["max_kb"])
    fps = int(params.get("fps", 15))
    if not 1 <= fps <= 30:
        raise Refusal("params.fps is 1 to 30")

    def opened(name: str) -> Any:
        try:
            with Image.open(name) as raw:
                picture = raw.convert("RGBA")
        except (OSError, ValueError):
            raise Failure(f"{name} is not a picture this image reads") from None
        if max(picture.size) > MAX_SIDE_IN:
            raise Failure(f"{name} is {picture.width}x{picture.height}: this op takes up to {MAX_SIDE_IN} px a side")
        return picture

    name = frame_names[0] if frame_names else str(params.get("image") or "")
    sources = [opened(n) for n in frame_names] if frame_names else [opened(name)]
    if len({s.size for s in sources}) != 1:
        raise Failure("every frame has the same size: " + ", ".join(sorted({f"{s.width}x{s.height}" for s in sources})))
    alpha = np.maximum.reduce([np.asarray(s)[..., 3] for s in sources])
    if not (alpha < ALPHA_SOLID).any():
        raise Failure(f"{name} has no transparent ground: cut the subject out first (image.cutout), then die-cut it")
    if not (alpha >= ALPHA_SOLID).any():
        raise Failure(f"{name} is transparent everywhere: there is no subject to cut")
    ys, xs = np.nonzero(alpha >= ALPHA_SOLID)
    box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    subjects = [s.crop(box) for s in sources]
    subject = subjects[0]
    side, margin = rules["size"], rules["margin"]
    pad = rim + (4 if shadow else 0) + 1
    room = side - 2 * margin - 2 * pad
    if room < 16:
        raise Refusal(f"a {rim} px rim leaves no room on a {side} px canvas: use a smaller params.rim")
    scale = room / max(subject.size)
    fit_size = (max(1, round(subject.width * scale)), max(1, round(subject.height * scale)))
    fitteds = [s.resize(fit_size, Image.LANCZOS) for s in subjects]
    fitted = fitteds[0]
    if rules["square"]:
        canvas_size = (side, side)
    else:
        long_w = fitted.width >= fitted.height
        other = (fitted.height if long_w else fitted.width) + 2 * (pad + margin)
        canvas_size = (side, min(side, other)) if long_w else (min(side, other), side)
    w, h = canvas_size
    ox, oy = (w - fitted.width) // 2, (h - fitted.height) // 2
    layers = []
    for f in fitteds:
        layer = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
        layer.paste(f, (ox, oy))
        layers.append(layer)
    union = np.maximum.reduce([np.asarray(la)[..., 3] for la in layers])
    solid = union >= ALPHA_SOLID
    grown = grow(solid, rim, np)
    rim_alpha = Image.fromarray((grown * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    base = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    if shadow:
        shade = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
        shade.putalpha(rim_alpha.point(lambda v: v * 90 // 255).filter(ImageFilter.GaussianBlur(2)))
        base.alpha_composite(shade, (2, 3) if w > 4 and h > 5 else (0, 0))
    border = Image.new("RGBA", canvas_size, COLOURS[colour_name] + (255,))
    border.putalpha(rim_alpha)
    base.alpha_composite(border)
    finished = []
    for layer in layers:
        frame = base.copy()
        frame.alpha_composite(layer)
        finished.append(frame)
    limit = rules["max_kb"] * 1024
    body, setting = encode(finished[0], kind, limit, finished[1:], round(1000 / fps))
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / f"sticker.{kind}"
    target.write_bytes(body)

    parts = pieces(grown, np)
    paths = []
    for part in parts:
        outline = simplify([(float(x), float(y)) for x, y in trace(part)], CUT_TOLERANCE)
        paths.append("M" + " L".join(f"{x:g},{y:g}" for x, y in outline) + " Z")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
           + "".join(f'<path d="{d}" fill="none" stroke="#ff00ff" stroke-width="1"/>' for d in paths) + "</svg>\n")
    (OUT / "cut.svg").write_text(svg)

    problems = []
    if len(body) > limit:
        problems.append(f"{len(body)} bytes is over {platform}'s {rules['max_kb']} KB after {setting}")
    if rules["square"] and canvas_size != (side, side):
        problems.append(f"{platform} wants {side}x{side}")
    if not rules["square"] and max(canvas_size) != side:
        problems.append(f"one side must be exactly {side} px")
    if len(parts) > 1:
        problems.append(f"the rim is {len(parts)} pieces: a die cut wants one; raise params.rim or join the parts")
    if margin:
        edge = solid
        inner = edge[margin:h - margin, margin:w - margin].sum()
        if inner != edge.sum():
            problems.append(f"the subject reaches inside {platform}'s {margin} px margin")
    report = {"schema": "render.die_cut.v1", "op": "image.die_cut", "output": target.as_posix(), "cut_line": "out/cut.svg",
              "platform": platform, "format": kind, "width": w, "height": h, "rim_px": rim,
              "rim_colour": colour_name, "shadow": shadow, "subject_box": [ox, oy, ox + fitted.width, oy + fitted.height],
              "frames": len(finished), "fps": fps if len(finished) > 1 else None,
              "duration_s": round(len(finished) / fps, 3) if len(finished) > 1 else None,
              "pieces": len(parts), "bytes": len(body), "limit_bytes": limit, "encoding": setting,
              "margin_px": margin, "fits": not problems, "problems": problems}
    (OUT / "die_cut.json").write_text(json.dumps(report, indent=1) + "\n")
    return report
