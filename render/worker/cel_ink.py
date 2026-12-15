"""``image.cel_ink``: cel tones and ink lines on a still, in our own numpy and Pillow code with no trained weights.

Toon, anime, comic and cut-out pages ask for two things a soft render lacks: a few flat tones per material, the
shadow tone shifted in hue rather than greyed, and drawn lines on the silhouette and between materials. This verb
makes both from any picture. ``regions`` names an optional matte of flat colours, one colour an object or material
(Blender's object-ID render with emission at one sample, a 2D tool's layer fills): region edges then come from it
exactly. Without it, regions are read from the picture's own hue and saturation, so a shadow on one material stays
one region and is toned, not inked.
"""
from __future__ import annotations

import colorsys
import json
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any

OUT = Path("out")
MAX_PIXELS = 8_300_000


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The picture gave no result worth using."""


def _open(name: str) -> Any:
    import numpy as np
    from PIL import Image
    try:
        with Image.open(name) as opened:
            pixels = np.asarray(opened.convert("RGB"))
    except (OSError, ValueError):
        raise Failure(f"{name} is not a picture") from None
    if pixels.shape[0] * pixels.shape[1] > MAX_PIXELS:
        raise Failure(f"{name} is {pixels.shape[1]}x{pixels.shape[0]}: this op reads up to {MAX_PIXELS} pixels (3840x2160)")
    return pixels


def labels_from_matte(matte: Any) -> Any:
    """One label a flat colour of the matte. The matte's colours are the 5-bit cells holding 0.05 % of its pixels or
    more (one within 16 of a commoner one is that colour dithered), and every pixel goes to the nearest of them, so dither or compression noise on a colour that sits on a cell
    boundary never splits one object into speckle (Blender dithers 8-bit output by default)."""
    import numpy as np
    x = matte.reshape(-1, 3).astype(np.int64)
    cell = ((x[:, 0] >> 3) << 10) | ((x[:, 1] >> 3) << 5) | (x[:, 2] >> 3)
    keys, inverse, counts = np.unique(cell, return_inverse=True, return_counts=True)
    kept: list[Any] = []
    for k in np.argsort(-counts):   # most common first; a centre within 16 of a kept one is the same colour dithered
        if counts[k] < max(1, 0.0005 * len(cell)):
            break
        centre = x[inverse == k].mean(0)
        if all(((centre - c) ** 2).sum() > 256 for c in kept):
            kept.append(centre)
    centres = np.array(kept, np.float32)
    label = np.empty(len(x), np.int64)
    for start in range(0, len(x), 262144):
        part = x[start:start + 262144].astype(np.float32)
        label[start:start + 262144] = ((part[:, None, :] - centres[None, :, :]) ** 2).sum(-1).argmin(1)
    from PIL import Image, ImageFilter   # islands of a few pixels (a 1-sample render's speckle) join their surround
    size = max(3, int(round(5 * min(matte.shape[:2]) / 1080)) | 1)
    return np.asarray(Image.fromarray(label.reshape(matte.shape[:2]).astype(np.uint8)).filter(ImageFilter.ModeFilter(size))).astype(np.int64)


def labels_from_picture(pixels: Any) -> Any:
    """Regions read from the picture by chroma: each channel over the brightest one (a light that dims a material
    scales all three alike, so the lit and shaded sides of one material keep their ratios), in sixths; greys and
    near-blacks by value in 4 bands. A 5 px mode filter then removes stray labels on anti-aliased edges."""
    import numpy as np
    from PIL import Image, ImageFilter
    x = pixels.astype(np.float32) / 255.0
    top = x.max(-1)
    ratio = np.minimum(5, (x / np.maximum(top, 1e-4)[..., None] * 6).astype(np.int64))
    grey = ((top - x.min(-1)) / np.maximum(top, 1e-4) < 0.12) | (top < 0.1)
    coloured = 8 + ratio[..., 0] * 36 + ratio[..., 1] * 6 + ratio[..., 2]
    lab = np.where(grey, np.minimum(3, (top * 4).astype(np.int64)), coloured)
    _, dense = np.unique(lab, return_inverse=True)
    smooth = Image.fromarray(dense.reshape(lab.shape).astype(np.uint8)).filter(ImageFilter.ModeFilter(5))
    return np.asarray(smooth).astype(np.int64)


def shadow_of(rgb: Any, shift: float) -> tuple[float, float, float]:
    """The shadow tone the toon and anime pages ask for: hue moved ``shift`` degrees toward blue, saturation up 15 %,
    value times 0.68 (not a darker grey)."""
    h, s, v = colorsys.rgb_to_hsv(*(float(c) / 255 for c in rgb))
    blue = 240 / 360
    d = ((blue - h + 0.5) % 1.0) - 0.5
    h = (h + max(-abs(d), min(abs(d), (1 if d > 0 else -1) * shift / 360))) % 1.0
    r, g, b = colorsys.hsv_to_rgb(h, min(1.0, s * 1.15 + 0.03), v * 0.68)
    return r * 255, g * 255, b * 255


def _disk_grow(mask: Any, radius: float) -> Any:
    import numpy as np
    r = int(np.ceil(radius))
    if r <= 0:
        return mask
    pad = np.pad(mask, r)
    out = np.zeros_like(mask)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= radius * radius + 0.25:
                out |= pad[r + dy:r + dy + mask.shape[0], r + dx:r + dx + mask.shape[1]]
    return out


def cel_ink(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        raise Absent("this image lacks numpy or Pillow") from None
    known = {"image", "regions", "tones", "line_px", "silhouette", "line_colour", "shadow_shift", "keep_background"}
    if set(params) - known:
        raise Refusal(f"params.{sorted(set(params) - known)[0]} is not one of this op's")
    pixels = _open(str(params["image"]))
    tones = int(params.get("tones", 2))
    line_px = float(params.get("line_px", 2.5))
    boost = float(params.get("silhouette", 1.5))
    colour = str(params.get("line_colour", "tint"))
    if re.fullmatch(r"[0-9A-Fa-f]{6}", colour):   # the op row's id form: rrggbb (an id holds no '#')
        colour = "#" + colour
    shift = float(params.get("shadow_shift", 15))
    if tones not in (0, 2, 3) or not 0 <= line_px <= 12 or not 1 <= boost <= 3 or not 0 <= shift <= 40:
        raise Refusal("tones is 0, 2 or 3; line_px 0 to 12; silhouette 1 to 3; shadow_shift 0 to 40")
    if colour != "tint" and not (len(colour) == 7 and colour.startswith("#")):
        raise Refusal("line_colour is tint or an rrggbb colour")
    scale = min(pixels.shape[:2]) / 1080
    # Regions and tones are read on a smoothed copy, so render noise and grain never flip single pixels between
    # labels or tones (a Cycles take at 40 samples is speckle otherwise); the tone mask is then cleaned with a mode filter.
    from PIL import ImageFilter
    soft = np.asarray(Image.fromarray(pixels).filter(ImageFilter.GaussianBlur(max(1.0, 3 * scale)))).astype(np.float32)
    if params.get("regions"):
        matte = _open(str(params["regions"]))
        if matte.shape != pixels.shape:
            matte = np.asarray(Image.fromarray(matte).resize(pixels.shape[1::-1], Image.NEAREST))
        lab = labels_from_matte(matte)
    else:
        lab = labels_from_picture(np.clip(soft, 0, 255).astype(np.uint8))
    border = np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])
    background = int(np.bincount(border).argmax())
    out = pixels.astype(np.float32).copy()
    light = soft @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    bases: dict[int, Any] = {}
    for k in np.unique(lab):
        part = lab == k
        if part.sum() < 16:
            continue
        if k == background and params.get("keep_background", True):
            continue
        cut = np.percentile(light[part], 70)
        base = pixels[part & (light >= cut)].reshape(-1, 3).mean(0) if (part & (light >= cut)).any() else pixels[part].mean(0)
        bases[int(k)] = base
        if tones == 0:
            continue
        shade = np.array(shadow_of(base, shift), np.float32)
        lo, hi = np.percentile(light[part], (8, 92))
        rel = np.clip((light - lo) / max(hi - lo, 1e-3), 0, 1)
        if tones == 2:
            pick = np.where(rel > 0.45, 1.0, 0.0)
        else:
            pick = np.where(rel > 0.62, 1.0, np.where(rel > 0.28, 0.5, 0.0))
        size = max(3, int(round(5 * scale)) | 1)
        pick = np.asarray(Image.fromarray((pick * 2).astype(np.uint8)).filter(ImageFilter.ModeFilter(size))).astype(np.float32) / 2
        tone = shade[None, :] + (base - shade)[None, :] * pick[part][:, None]
        out[part] = tone
    edge = np.zeros(lab.shape, bool)
    sil = np.zeros(lab.shape, bool)
    for a, b in ((lab[:, 1:], lab[:, :-1]), (lab[1:, :], lab[:-1, :])):
        diff = a != b
        touches = (a == background) | (b == background)
        if a.shape[1] != lab.shape[1]:
            edge[:, 1:] |= diff
            sil[:, 1:] |= diff & touches
        else:
            edge[1:, :] |= diff
            sil[1:, :] |= diff & touches
    inner = _disk_grow(edge & ~sil, max(0.0, line_px * scale / 2))
    outer = _disk_grow(sil, max(0.0, line_px * boost * scale / 2))
    ink = (inner | outer) if line_px > 0 else np.zeros(lab.shape, bool)
    if colour == "tint":
        tint = np.zeros_like(out)
        for k, base in bases.items():
            tint[lab == k] = base * 0.4
        tint[lab == background] = out[lab == background].mean(0) * 0.25
        grown = tint.copy()
        for _ in range(int(np.ceil(line_px * boost * scale))):
            fill = (grown.sum(-1) == 0)
            if not fill.any():
                break
            sh = np.roll(grown, 1, 0)
            grown[fill] = sh[fill]
        ink_rgb = grown
    else:
        ink_rgb = np.broadcast_to(np.array([int(colour[i:i + 2], 16) for i in (1, 3, 5)], np.float32), out.shape)
    out[ink] = ink_rgb[ink]
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT / "cel_ink.png")
    report = {"op": "image.cel_ink", "size": [int(pixels.shape[1]), int(pixels.shape[0])], "tones": tones,
              "line_px": line_px, "silhouette": boost, "line_colour": colour, "shadow_shift": shift,
              "regions": "matte" if params.get("regions") else "read from the picture's hue and saturation",
              "region_count": len(bases), "ink_share": round(float(ink.mean()), 5),
              "silhouette_share": round(float(outer.mean()), 5)}
    (OUT / "cel_ink.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"regions": len(bases), "ink_share": report["ink_share"]}
