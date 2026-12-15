"""``measure.grain``, ``image.streamlines`` and ``image.torn_edge``: film grain and gate weave read from footage, hatching
that follows a direction field, and torn-paper cut-outs, in numpy and Pillow (FFmpeg decodes the footage).

``tool_run.py`` loads this file beside itself in the graphics interpreter and calls ``grain``, ``streamlines`` or
``torn_edge`` with the call's params and the image's tools. ``Refusal`` is a call that cannot be run as asked;
``Failure`` an input that gave no result worth using; ``Absent`` the image's lack of FFmpeg.

Grain is the footage less its own blur (a Gaussian of sigma 1.5 px): its spread per quarter of the brightness range,
and its size, the lag at which the residual's correlation with itself falls under one half. Gate weave is the frame to
frame shift found by half-whitened FFT cross-correlation, less its own 9-frame moving average (so a pan is not weave): its spread in
pixels and the period of its strongest swing.

Streamlines follow a direction field: the picture's isophotes (perpendicular to its smoothed brightness gradient, so
lines wrap round a shaded form) or a flow field from a ``.npz`` (``u``, ``v``, as ``physics`` and ``video`` operations
write). Darker tones get more layers of lines, each layer its own separation, drawn as SVG polylines and a PNG.
"""
from __future__ import annotations

import json
import math
import subprocess
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np

OUT = Path("out")
#: The most frames the grain measure reads, and the largest side they are read at.
GRAIN_FRAMES_MAX = 240
GRAIN_SIDE = 960
#: The most streamlines a picture gets.
LINES_MAX = 20000


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The input gave no result worth using."""


def _write_json(name: str, doc: Any) -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def blur(a: np.ndarray, sigma: float) -> np.ndarray:
    """A separable Gaussian blur, edges held."""
    r = max(1, int(3 * sigma))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    pad = np.pad(a, r, mode="edge")
    rows = sum(k[i] * pad[:, i:i + a.shape[1]] for i in range(2 * r + 1))
    return sum(k[i] * rows[i:i + a.shape[0], :] for i in range(2 * r + 1))


def shift_between(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    """The (dx, dy) that moves ``a`` onto ``b``: the peak of their FFT cross-correlation, half-whitened (the cross
    spectrum over the square root of its magnitude) so edges count without grain noise taking over, with a parabolic
    sub-pixel peak."""
    window = np.outer(np.hanning(a.shape[0]), np.hanning(a.shape[1]))
    fa, fb = np.fft.fft2((a - a.mean()) * window), np.fft.fft2((b - b.mean()) * window)
    cross = fb * np.conj(fa)
    corr = np.fft.ifft2(cross / np.maximum(np.sqrt(np.abs(cross)), 1e-12)).real
    py, px = np.unravel_index(int(corr.argmax()), corr.shape)

    def sub(c_m, c_0, c_p):
        d = c_m - 2 * c_0 + c_p
        return 0.0 if abs(d) < 1e-12 else 0.5 * (c_m - c_p) / d
    h, w = corr.shape
    dy = py + sub(corr[(py - 1) % h, px], corr[py, px], corr[(py + 1) % h, px])
    dx = px + sub(corr[py, (px - 1) % w], corr[py, px], corr[py, (px + 1) % w])
    return (dx - w if dx > w / 2 else dx), (dy - h if dy > h / 2 else dy)


def grain_facts(frames: list[np.ndarray]) -> dict[str, Any]:
    """Grain spread by brightness band, grain size and gate weave from grey frames (0 to 255)."""
    bands = [[] for _ in range(4)]
    sizes = []
    for frame in frames:
        residual = frame - blur(frame, 1.5)
        band = np.clip((blur(frame, 1.5) / 64).astype(int), 0, 3)
        for b in range(4):
            values = residual[band == b]
            if values.size > 500:
                bands[b].append(float(values.std()))
        r = residual - residual.mean()
        var = float((r * r).mean()) or 1e-12
        size = 1
        for lag in range(1, 9):
            c = float((r[:, lag:] * r[:, :-lag]).mean()) / var
            if c < 0.5:
                size = lag
                break
        else:
            size = 9
        sizes.append(size)
    shifts = [shift_between(frames[i], frames[i + 1]) for i in range(len(frames) - 1)]
    path = np.cumsum(np.array(shifts or [(0.0, 0.0)]), axis=0)
    if len(path) >= 9:
        kernel = np.ones(9) / 9
        smooth = np.column_stack([np.convolve(np.pad(path[:, i], 4, mode="edge"), kernel, "valid") for i in (0, 1)])
        weave = path - smooth
    else:
        weave = path - path.mean(axis=0)
    period = None
    if len(weave) >= 16:
        axis = int(weave[:, 1].std() > weave[:, 0].std())       # the period of the larger swing
        spectrum = np.abs(np.fft.rfft(weave[:, axis] - weave[:, axis].mean()))
        k = int(spectrum[1:].argmax()) + 1
        period = round(len(weave) / k, 2)
    per_band = [round(float(np.median(b)), 3) if b else None for b in bands]
    known = [v for v in per_band if v is not None]
    return {"frames": len(frames), "grain_std_by_band": per_band,
            "grain_std": round(float(np.median(known)), 3) if known else None,
            "grain_size_px": int(np.median(sizes)) if sizes else None,
            "weave_rms_px": [round(float(weave[:, 0].std()), 3), round(float(weave[:, 1].std()), 3)],
            "weave_period_frames": period}


def grain(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/grain.json`` from ``params.video`` (or a still, for grain alone)."""
    ffmpeg = tools.get("ffmpeg")
    if not ffmpeg:
        raise Absent("this image has no FFmpeg to decode the footage")
    count = int(params.get("frames") or 96)
    probe = subprocess.run([ffmpeg, "-v", "error", "-i", str(params["video"]), "-frames:v", "1", "-vf",
                            f"scale='min({GRAIN_SIDE},iw)':-2", "-f", "image2pipe", "-vcodec", "pgm", "-"],
                           capture_output=True, check=False)
    if probe.returncode or not probe.stdout:
        raise Failure(f"{params['video']} gave no frame: {probe.stderr.decode(errors='replace')[-300:]}")
    header = probe.stdout.split(b"\n", 3)
    w, h = (int(v) for v in header[1].split())
    raw = subprocess.run([ffmpeg, "-v", "error", "-i", str(params["video"]), "-frames:v", str(count), "-vf",
                          f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"], capture_output=True, check=False).stdout
    frames = [np.frombuffer(raw[i:i + w * h], np.uint8).reshape(h, w).astype(np.float64)
              for i in range(0, len(raw) - w * h + 1, w * h)]
    if not frames:
        raise Failure(f"{params['video']} decoded to no frames")
    facts = grain_facts(frames)
    facts["size"] = [w, h]
    _write_json("grain.json", facts)
    return {"grain_std": facts["grain_std"], "weave_rms_px": facts["weave_rms_px"]}


# -- image.streamlines -------------------------------------------------------------------------------------------

def direction_field(grey: np.ndarray, sigma: float) -> tuple[np.ndarray, np.ndarray]:
    """Unit isophote directions from the structure tensor (smoothed outer product of the gradient)."""
    gy, gx = np.gradient(blur(grey, 1.0))
    jxx, jyy, jxy = blur(gx * gx, sigma), blur(gy * gy, sigma), blur(gx * gy, sigma)
    angle = 0.5 * np.arctan2(2 * jxy, jxx - jyy) + math.pi / 2       # across the gradient: along the form
    return np.cos(angle), np.sin(angle)


def trace(u, v, start, step, max_len, ok) -> list[tuple[float, float]]:
    h, w = u.shape
    line = [start]
    for sign in (1, -1):
        x, y = start
        px, py = u[int(y), int(x)] * sign, v[int(y), int(x)] * sign
        pts = []
        for _ in range(max_len):
            dx, dy = u[int(y), int(x)], v[int(y), int(x)]
            if dx * px + dy * py < 0:                                 # an axis field has no sign: keep going forward
                dx, dy = -dx, -dy
            x, y, px, py = x + step * dx, y + step * dy, dx, dy
            if not (0 <= x < w and 0 <= y < h) or not ok(x, y):
                break
            pts.append((x, y))
        line = (pts[::-1] + line) if sign == -1 else (line + pts)
    return line


def streamlines(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/lines.svg``, ``out/lines.png`` and ``out/lines.json``."""
    from PIL import Image, ImageDraw  # noqa: PLC0415 - the gfx interpreter's

    try:
        with Image.open(str(params["image"])) as picture:
            grey = np.asarray(picture.convert("L"), np.float64)
    except (OSError, ValueError) as error:
        raise Failure(f"{params['image']} is not a picture this image reads: {error}") from None
    h, w = grey.shape
    if params.get("field"):
        try:
            data = np.load(str(params["field"]))
            u, v = np.asarray(data["u"], float), np.asarray(data["v"], float)
        except (OSError, KeyError, ValueError) as error:
            raise Failure(f"{params['field']} is not an .npz holding u and v: {error}") from None
        if u.ndim == 3:
            u, v = u[0], v[0]
        if u.shape != (h, w):
            ys, xs = (np.linspace(0, s - 1, t).astype(int) for s, t in zip(u.shape, (h, w)))
            u, v = u[np.ix_(ys, xs)], v[np.ix_(ys, xs)]
        norm = np.maximum(np.hypot(u, v), 1e-9)
        u, v, source = u / norm, v / norm, "field"
    else:
        u, v = direction_field(grey, float(params.get("smooth", 4)))
        source = "isophotes"
    spacing, levels = float(params.get("spacing", 6)), int(params.get("layers", 3))
    tone = blur(grey, 2.0) / 255
    taken = np.zeros((h, w), bool)
    lines: list[tuple[int, list[tuple[float, float]]]] = []
    rng = np.random.default_rng(int(params.get("seed") or 1))
    for layer in range(levels):
        gap = spacing / (layer + 1) ** 0.5
        limit = 1 - (layer + 1) / (levels + 1)
        occ = np.zeros((int(h / gap) + 1, int(w / gap) + 1), bool)
        seeds = [(x + rng.random() * gap, y + rng.random() * gap)
                 for y in np.arange(0, h - 1, gap) for x in np.arange(0, w - 1, gap)]
        rng.shuffle(seeds)
        for sx, sy in seeds:
            if len(lines) >= LINES_MAX:
                break
            if not (0 <= sx < w and 0 <= sy < h) or tone[int(sy), int(sx)] > limit or occ[int(sy / gap), int(sx / gap)]:
                continue

            def ok(x, y, gap=gap, occ=occ, limit=limit):
                return tone[int(y), int(x)] <= limit and not occ[int(y / gap), int(x / gap)]
            line = trace(u, v, (sx, sy), 1.0, int(params.get("max_length", 200)), ok)
            if len(line) < 4:
                continue
            for x, y in line:
                occ[int(y / gap), int(x / gap)] = True
                taken[int(y), int(x)] = True
            lines.append((layer, line))
    if not lines:
        raise Failure("no line was drawn: the picture is lighter than every layer's tone (lower spacing or add layers)")
    ink = str(params.get("ink", "#1a1a1a"))
    canvas = Image.new("RGB", (w, h), "white")
    draw = ImageDraw.Draw(canvas)
    paths = []
    for _layer, line in lines:
        draw.line([(round(x, 1), round(y, 1)) for x, y in line], fill=ink, width=1)
        paths.append('<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in line[::2] + line[-1:]) + '"/>')
    OUT.mkdir(exist_ok=True)
    canvas.save(OUT / "lines.png")
    (OUT / "lines.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
                                   f'viewBox="0 0 {w} {h}"><g fill="none" stroke="{ink}" stroke-width="1">'
                                   + "".join(paths) + "</g></svg>\n", encoding="utf-8")
    counts = [sum(1 for layer, _ in lines if layer == k) for k in range(levels)]
    _write_json("lines.json", {"source": source, "lines": len(lines), "by_layer": counts,
                               "points": sum(len(line) for _, line in lines), "size": [w, h]})
    return {"lines": len(lines), "source": source}


# -- image.torn_edge ---------------------------------------------------------------------------------------------

def torn_edge(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/torn.png`` and ``out/torn.json``: the picture cut out on a torn paper edge with a rim and a shadow."""
    from PIL import Image, ImageChops, ImageFilter  # noqa: PLC0415 - the gfx interpreter's

    try:
        with Image.open(str(params["image"])) as picture:
            art = picture.convert("RGBA")
    except (OSError, ValueError) as error:
        raise Failure(f"{params['image']} is not a picture this image reads: {error}") from None
    rim, rough = int(params.get("rim", 6)), float(params.get("roughness", 0.6))
    shadow = int(params.get("shadow", 8))
    margin = rim * 3 + shadow * 2
    w, h = art.width + 2 * margin, art.height + 2 * margin
    base = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    base.paste(art, (margin, margin))
    alpha = base.getchannel("A").point(lambda a: 255 if a > 127 else 0)
    if alpha.getbbox() is None:
        raise Failure("the picture is wholly clear: give one with an opaque shape or a mask in its alpha")
    rng = np.random.default_rng(int(params.get("seed") or 1))
    noise = sum((blur(rng.random((h, w)), s) - 0.5) * (s ** 0.5) for s in (1.0, 2.5, 6.0))
    noise = noise / max(float(np.abs(noise).max()), 1e-9)

    def tear(mask: Image.Image, grow: int) -> np.ndarray:
        grown = mask.filter(ImageFilter.MaxFilter(2 * grow + 1)) if grow else mask
        soft = blur(np.asarray(grown, float) / 255, max(1.0, grow / 2 + 1))
        return (soft + rough * 0.5 * noise) > 0.5
    paper = tear(alpha, rim)
    inner = tear(alpha, 0) & paper
    paper_rgb = np.array(Image.new("RGB", (1, 1), str(params.get("paper", "#f4efe4"))).getpixel((0, 0)), float)
    fibre = 1 + 0.06 * (blur(rng.random((h, w)), 0.7) - 0.5) * 4
    out = np.zeros((h, w, 4))
    out[..., :3] = paper_rgb * fibre[..., None]
    pixels = np.asarray(base, float)
    out[inner, :3] = pixels[inner, :3]
    out[..., 3] = paper * 255
    cut = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")
    shade = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        mask = Image.fromarray((paper * 110).astype(np.uint8)).filter(ImageFilter.GaussianBlur(shadow / 2))
        shade.putalpha(ImageChops.offset(mask, shadow // 2, shadow))
    final = Image.alpha_composite(shade, cut)
    OUT.mkdir(exist_ok=True)
    final.save(OUT / "torn.png")
    torn_px = int(paper.sum() - inner.sum())
    _write_json("torn.json", {"size": [w, h], "margin": margin, "rim_px": rim, "rim_area_px": torn_px,
                              "art_kept_share": round(float(inner.sum() / max(1, (np.asarray(alpha) > 0).sum())), 4)})
    return {"rim_area_px": torn_px}
