"""``measure.grade``: a picture's grade as numbers and as scopes, in one call. The numbers are the ones a colourist
reads off the scopes (black and white points, contrast, clipping, saturation, and the colour balance of shadows,
mid-tones and highlights); the scopes are a luma waveform, an RGB parade and a vectorscope in one PNG. With a
reference picture the report also gives how far each number moved. numpy and Pillow."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
MAX_PIXELS = 8_300_000
LUMA = (0.2126, 0.7152, 0.0722)
PANEL = 256
# Each style's signature: report readings and the band [low, high] a take of that style falls in, with the trait
# its page names. Filled from the style pages' "Define the look first"; a page's Checks names its own line here.
SIGNATURES: dict[str, dict[str, tuple[float, float, str]]] = {
    "anime": {"lines.density": (0.5, 6, "drawn lines on the silhouette and between materials"),
              "lines.luma": (14, 70, "lines tinted from the fill beside them, not black"),
              "tone.levels": (12, 51, "a painted, graded background behind flat cels"),
              "tone.smooth_share": (0, 30, "cels with hard tone edges, not washes")},
    "toon-and-cel": {"lines.density": (0.8, 6, "ink lines on the silhouette and creases"),
                     "lines.luma": (0, 14, "near-black ink"),
                     "tone.levels": (0, 22, "flat cel tones, no ramps"),
                     "texture.grain": (0, 0.15, "clean paint, no paper")},
    "flat-vector": {"lines.density": (0, 1.1, "no outlines"), "lines.luma": (15, 100, "no black ink outlines"), "texture.grain": (0, 0.15, "no texture"),
                    "tone.levels": (0, 14, "flat fills, no gradients"),
                    "hues.chroma_share": (10, 100, "accents fill a tenth of every frame")},
    "2d-cut-out-and-rigged-puppet": {"lines.density": (1.0, 20, "an outline around every part"),
                                     "texture.grain": (0.2, 1.5, "flat paper fills with a light tooth"),
                                     "tone.flat_share": (85, 100, "flat fills, no litho or dry-brush grain")},
    "isometric-and-miniature": {"hues.count": (3, 12, "four to six object hues"),
                                "hues.chroma_share": (40, 100, "a coloured set on a plain ground in the shadow side's hue"),
                                "lines.density": (0, 1.0, "shapes, not drawn lines"),
                                "texture.grain": (0, 0.4, "clean rendered surfaces")},
    "abstract-3d-motion-design": {"hues.count": (0, 3, "three to five colours, mostly pastel"),
                                  "hues.chroma_share": (0, 30, "an off-white backdrop"),
                                  "tone.levels": (18, 51, "soft studio light falling across satin forms"),
                                  "lines.density": (0, 1.0, "no drawn lines"),
                                  "texture.grain": (0, 0.4, "clean satin surfaces, no paper or grain"),
                                  "tone.smooth_share": (0.8, 100, "shading that turns across the forms, not flat cels")},
    "painted-watercolour-and-matte": {"texture.grain": (0.5, 8, "paper grain"),
                                      "tone.smooth_share": (30, 100, "soft washed edges")},
    "photoreal-3d": {"texture.grain": (0, 0.4, "a clean render, no paper"),
                     "tone.levels": (18, 51, "physical light falloff"),
                     "luma.contrast": (25, 100, "a real exposure range"),
                     "lines.density": (0, 1.0, "no drawn lines"),
                     "hues.chroma_share": (0, 30, "natural materials, not a saturated set"),
                     "tone.smooth_share": (0.8, 100, "light that falls off across surfaces, not flat cels"),
                     "tone.flat_share": (88, 100, "continuous surfaces, no splat speckle")},
    "splat-and-scanned-reality": {"tone.flat_share": (50, 85, "splat speckle breaks every surface"),
                                  "texture.grain": (0.15, 3, "a fine speckle left by the splats")},
    "anamorphic-widescreen-cinema": {"clipped.black": (0.3, 0.7, "2.39 bars above and below the picture"),
                                     "texture.grain": (0.3, 4, "fine monochrome grain, last in the chain")},
    "kinetic-typography": {"clipped.black": (0, 0.05, "a near-black ground, not letterbox bars"),
                           "texture.grain": (0, 0.15, "no texture"),
                           "hues.count": (0, 1, "one accent"),
                           "luma.mean": (0, 30, "light type on near-black")},
    "memphis-design": {"clipped.white": (0.5, 1, "a white ground"), "texture.grain": (0, 0.15, "no grain"),
                       "tone.levels": (0, 16, "flat pattern fills"), "lines.luma": (0, 30, "black outlines")},
    "mid-century-modern-cartoon": {"texture.grain": (4.4, 7.5, "dry brush in the fills"),
                                   "lines.density": (0, 3, "a few open charcoal lines, not dense script")},
    "mid-century-modern": {"texture.grain": (1.8, 3.6, "dry-brush edges and paper grain 2 to 4"),
                           "tone.flat_share": (0, 20, "no clean vector fills")},
    "illuminated-manuscript-and-gold-leaf": {"texture.grain": (3.3, 6, "vellum grain"),
                                             "lines.density": (3, 12, "ink keylines and dense script"),
                                             "luma.median": (78, 92, "a vellum page, not white paper")},
    "crayon-and-oil-pastel": {"luma.median": (95, 100, "white drawing paper"), "lines.width_px": (4, 12, "a 4 to 8 px waxy outline"),
                              "texture.grain": (2, 6, "paper tooth")},
    "art-nouveau-and-deco-poster": {"texture.grain": (3, 6.5, "litho grain 3 to 6"), "lines.width_px": (4, 12, "a brown keyline 2 to 4 px with ornament")},
    "bauhaus-geometric": {"hues.count": (3, 12, "red, yellow and blue, each a twentieth of the frame or more"),
                          "clipped.white": (0, 0.05, "an off-white ground"), "texture.grain": (0, 2, "no texture, or paper grain at most 2")},
    "constructivist-poster": {"hues.count": (0, 2, "red and its shade on cream"), "hues.chroma_share": (35, 100, "red over a fifth of the frame"),
                              "texture.grain": (1, 3.5, "paper grain 1 to 3")},
    "brutalist-web": {"clipped.white": (0.4, 1, "a pure white page"), "texture.grain": (0, 0.15, "no grain"),
                      "hues.count": (0, 2, "at most two clash colours"), "lines.luma": (0, 10, "black box borders")},
}


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The picture gave no result worth using."""


def numbers(pixels: Any) -> dict[str, Any]:
    """A picture's grade in numbers: every level is a percentage of full scale (0 black, 100 white)."""
    import numpy as np
    x = pixels.reshape(-1, 3).astype(np.float64) / 255.0
    light = x @ np.array(LUMA)
    p1, p10, p50, p90, p99 = (float(v) for v in np.percentile(light, (1, 10, 50, 90, 99)))
    top, low = x.max(axis=1), x.min(axis=1)
    sat = np.where(top > 1e-6, (top - low) / np.maximum(top, 1e-6), 0.0)
    pc = lambda v: round(100 * float(v), 2)   # noqa: E731
    balance = {}
    for name, part in (("shadows", light < 1 / 3), ("mids", (light >= 1 / 3) & (light < 2 / 3)), ("highlights", light >= 2 / 3)):
        mean = x[part].mean(axis=0) if part.any() else None
        balance[name] = None if mean is None else {"share": round(float(part.mean()), 4), "red_minus_green": pc(mean[0] - mean[1]),
                                                   "blue_minus_green": pc(mean[2] - mean[1])}
    return {"luma": {"mean": pc(light.mean()), "median": pc(p50), "black_point": pc(p1), "white_point": pc(p99),
                     "contrast": pc(p90 - p10)},
            "clipped": {"black": pc((top <= 1 / 255).mean()), "white": pc((low >= 254 / 255).mean()),
                        "channel": pc(((top >= 254 / 255) & (low < 254 / 255)).mean())},
            "saturation": {"mean": pc(sat.mean()), "p95": pc(np.percentile(sat, 95))}, "balance": balance,
            "palette": palette(pixels), "texture": texture(light.reshape(pixels.shape[:2])),
            "lines": lines(light.reshape(pixels.shape[:2])), "tone": tone(light.reshape(pixels.shape[:2])),
            "hues": hues(x, sat)}


def _shift_stack(a: Any, k: int, pick: Any) -> Any:
    """The minimum or maximum over a k x k window (k odd), by shifted copies: numpy only."""
    import numpy as np
    r = k // 2
    pad = np.pad(a, r, mode="edge")
    out = a.copy()
    for i in range(k):
        for j in range(k):
            out = pick(out, pad[i:i + a.shape[0], j:j + a.shape[1]])
    return out


def _runs(mask: Any) -> Any:
    """For each true pixel, the length of the run of true pixels it sits in along the rows."""
    import numpy as np
    out = np.zeros(mask.shape, dtype=np.int32)
    for y in range(mask.shape[0]):
        row = mask[y]
        if not row.any():
            continue
        edges = np.diff(np.concatenate(([0], row.astype(np.int8), [0])))
        starts, ends = np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)
        for a, b in zip(starts, ends):
            out[y, a:b] = b - a
    return out


def lines(light: Any) -> dict[str, Any]:
    """Drawn ink lines, the trait toon, anime, comic and cut-out pages ask for and flat vector and 3D renders lack.
    A line pixel is one a grey closing removes: luma at least 15 % below the brightest value its window can bridge,
    with a window of 7 px at 1080 (scaled with the short side), so strokes up to about 6 px count and type, solid
    shapes and shadows do not. ``density`` is their share in per cent; ``width_px`` the median thickness (the shorter
    of the row and column run through each line pixel, at the picture's own size); ``darkness`` how far below its
    surround a line sits, in per cent of full scale; ``luma`` the lines' own mean luma (near 0 is black ink, higher is
    a tinted line)."""
    import numpy as np
    k = max(5, int(round(7 * min(light.shape) / 1080)) | 1)
    closed = _shift_stack(_shift_stack(light, k, np.maximum), k, np.minimum)
    gap = closed - light
    line = gap > 0.15
    if line.mean() < 1e-5:
        return {"density": 0.0, "width_px": 0.0, "darkness": 0.0, "luma": None}
    width = np.minimum(_runs(line), _runs(line.T).T)[line]
    return {"density": round(100 * float(line.mean()), 3), "width_px": round(float(np.median(width)), 2),
            "darkness": round(100 * float(gap[line].mean()), 2), "luma": round(100 * float(light[line].mean()), 2)}


def tone(light: Any) -> dict[str, Any]:
    """How the shading is made: ``flat_share`` is the per cent of pixels on a flat fill (luma varies under 1.5 % across
    their 3 x 3 neighbourhood), ``smooth_share`` the per cent on a soft ramp (1.5 % to 8 %: rendered shading, gradients,
    airbrush), ``flat_steps`` how many luma levels (2 % bins, each 0.5 % of the picture or more) the flat fills use,
    which is the count of cel steps and poster tones, and ``levels`` how many 2 % luma bins hold 0.3 % of the picture or
    more: a few for flat fills and cels, many for graded backgrounds and rendered light falloff, which change too
    slowly for a 3 x 3 window to see."""
    import numpy as np
    spread = _shift_stack(light, 3, np.maximum) - _shift_stack(light, 3, np.minimum)
    flat = spread < 0.015
    smooth = (spread >= 0.015) & (spread < 0.08)
    levels = np.bincount(np.clip((light[flat] * 50).astype(np.int64), 0, 50), minlength=51) / light.size
    every = np.bincount(np.clip((light.ravel() * 50).astype(np.int64), 0, 50), minlength=51) / light.size
    return {"flat_share": round(100 * float(flat.mean()), 2), "smooth_share": round(100 * float(smooth.mean()), 2),
            "flat_steps": int((levels >= 0.005).sum()), "levels": int((every >= 0.003).sum())}


def hues(x: Any, sat: Any) -> dict[str, Any]:
    """The palette as hues: ``chroma_share`` is the per cent of pixels with saturation over 0.25 and value over 0.15;
    ``count`` how many of twelve 30-degree hue sectors hold 3 % or more of those pixels (a limited palette reads 1 to
    3, a full one 5 or more)."""
    import numpy as np
    top = x.max(axis=1)
    keep = (sat > 0.25) & (top > 0.15)
    if keep.sum() < 50:
        return {"chroma_share": round(100 * float(keep.mean()), 2), "count": 0}
    r, g, b = x[keep].T
    h = (np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) + 360) % 360
    share = np.bincount((h // 30).astype(np.int64) % 12, minlength=12) / keep.sum()
    return {"chroma_share": round(100 * float(keep.mean()), 2), "count": int((share >= 0.03).sum())}


def reading(report: Mapping[str, Any], path: str) -> Any:
    """A report value by its dotted name (``lines.density``)."""
    value: Any = report
    for part in path.split("."):
        value = value.get(part) if isinstance(value, Mapping) else None
    return value


def signature_checks(report: Mapping[str, Any], style: str) -> dict[str, Any]:
    """The style's signature (``SIGNATURES``) read on this report, in the row-check form
    ``{style, checks: [{id, ok, value, limit, trait}], failed, verdict}``: a take that lacks the style's traits fails."""
    checks = []
    for path, (low, high, trait) in SIGNATURES[style].items():
        value = reading(report, path)
        ok = isinstance(value, (int, float)) and low <= value <= high
        checks.append({"id": f"{style}:{path}", "ok": bool(ok), "value": value, "limit": [low, high], "trait": trait})
    failed = [c["id"] for c in checks if not c["ok"]]
    return {"style": style, "checks": checks, "failed": failed, "verdict": "fail" if failed else "pass"}


def texture(light: Any) -> dict[str, Any]:
    """What sits on top of the colours, in per cent: ``edges`` is the share of pixels where luma steps by more than 8 %
    to a neighbour (line work, hatching, dither); ``grain`` is twice the robust standard deviation of luma less its
    3 x 3 mean, read away from edges (film grain, paper, noise; 0 on flat fills)."""
    import numpy as np
    step = np.zeros_like(light)
    step[:, :-1] = np.maximum(step[:, :-1], np.abs(np.diff(light, axis=1)))
    step[:-1, :] = np.maximum(step[:-1, :], np.abs(np.diff(light, axis=0)))
    edge = step > 0.08
    pad = np.pad(light, 1, mode="edge")
    mean = sum(pad[i:i + light.shape[0], j:j + light.shape[1]] for i in range(3) for j in range(3)) / 9.0
    high = (light - mean)[~edge]
    grain = 0.0 if high.size == 0 else 2 * 1.4826 * float(np.median(np.abs(high - np.median(high))))
    return {"edges": round(100 * float(edge.mean()), 2), "grain": round(100 * grain, 2)}


def palette(pixels: Any) -> dict[str, Any]:
    """The colours a picture is made of: each pixel quantised to 5 bits a channel, a colour counted when it holds at
    least 0.1 % of the pixels (so anti-aliasing and grain below that are not colours). ``top`` lists up to sixteen with
    their shares, as the mean of the pixels in each 5-bit cell."""
    import numpy as np
    x = pixels.reshape(-1, 3).astype(np.int64)
    cell = ((x[:, 0] >> 3) << 10) | ((x[:, 1] >> 3) << 5) | (x[:, 2] >> 3)
    keys, inverse, counts = np.unique(cell, return_inverse=True, return_counts=True)
    share = counts / max(1, len(cell))
    order = np.argsort(-counts)
    top = []
    for k in order[:16]:
        mean = x[inverse == k].mean(axis=0)
        top.append({"hex": "#%02x%02x%02x" % tuple(int(round(v)) for v in mean), "share": round(float(share[k]), 4)})
    return {"colours": int((share >= 0.001).sum()), "top_share": round(float(sum(t["share"] for t in top)), 4), "top": top}


def palette_distance(a: Mapping[str, Any], b: Mapping[str, Any]) -> float:
    """How far palette ``a`` sits from palette ``b``: each of a's top colours goes to its nearest colour in b, the
    distance (RGB, per cent of the cube's diagonal) weighted by its share. 0 is the same colours."""
    rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))   # noqa: E731
    them = [rgb(t["hex"]) for t in b["top"]]
    total = sum(t["share"] for t in a["top"]) or 1.0
    far = sum(t["share"] * min(sum((p - q) ** 2 for p, q in zip(rgb(t["hex"]), c)) ** 0.5 for c in them) for t in a["top"])
    return round(100 * far / total / (3 ** 0.5 * 255), 2)


def _trace(columns: Any, levels: Any, wide: int) -> Any:
    """Counts of ``levels`` (0 to 255) by column, as a PANEL-high picture whose brightness is the log of the count."""
    import numpy as np
    # levels are 8-bit: a weighted sum that lands a hair under a whole level is that level, not the one below
    count, _, _ = np.histogram2d(np.rint(levels).ravel(), columns.ravel(), bins=(PANEL, wide), range=((0, 256), (0, wide)))
    shown = np.log1p(count[::-1]) / max(1e-9, float(np.log1p(count.max())))
    return (shown * 255).astype(np.uint8)


def scopes(pixels: Any) -> Any:
    """The waveform, the parade and the vectorscope side by side as one RGB array, PANEL high."""
    import numpy as np
    height, width = pixels.shape[:2]
    x = pixels.astype(np.float64)
    column = np.broadcast_to((np.arange(width) * PANEL // width)[None, :], (height, width))
    light = x @ np.array(LUMA)
    wave = _trace(column, light, PANEL)
    third = np.broadcast_to((np.arange(width) * 85 // width)[None, :], (height, width))
    blank = np.zeros((PANEL, PANEL), dtype=np.uint8)
    panels = [np.stack([blank, wave, blank], axis=-1)]
    parade = np.zeros((PANEL, 255, 3), dtype=np.uint8)
    for channel in range(3):
        parade[:, channel * 85:(channel + 1) * 85, channel] = _trace(third, x[:, :, channel], 85)
    panels.append(parade)
    cb = (x[:, :, 2] - light) / 1.8556 + 128
    cr = (x[:, :, 0] - light) / 1.5748 + 128
    count, _, _ = np.histogram2d(cr.ravel(), cb.ravel(), bins=(PANEL, PANEL), range=((0, 256), (0, 256)))
    vector = (np.log1p(count[::-1]) / max(1e-9, float(np.log1p(count.max()))) * 255).astype(np.uint8)
    vector[PANEL // 2, ::4] = np.maximum(vector[PANEL // 2, ::4], 70)
    vector[::4, PANEL // 2] = np.maximum(vector[::4, PANEL // 2], 70)
    panels.append(np.repeat(vector[..., None], 3, axis=-1))
    for panel in panels[:2]:                                    # 0, 50 and 100 per cent
        for row in (0, PANEL // 2, PANEL - 1):
            panel[row, ::6] = np.maximum(panel[row, ::6], 60)
    gap = np.full((PANEL, 4, 3), 30, dtype=np.uint8)
    return np.concatenate([panels[0], gap, panels[1], gap, panels[2]], axis=1)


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


def measure(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    try:
        import numpy  # noqa: F401
        from PIL import Image
    except ImportError:
        raise Absent("this image lacks numpy or Pillow") from None
    unknown = set(params) - {"image", "reference", "style"}
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    style = params.get("style")
    if style is not None and style not in SIGNATURES:
        raise Refusal(f"params.style {style!r} has no signature; known: {', '.join(sorted(SIGNATURES))}")
    pixels = _open(str(params["image"]))
    report = {"op": "measure.grade", "size": [int(pixels.shape[1]), int(pixels.shape[0])], **numbers(pixels),
              "scopes": {"file": "out/scopes.png", "panels": ["luma waveform (green)", "red, green and blue parade", "vectorscope"],
                         "reads": "left to right as the picture; up is brighter; the vectorscope's centre is no colour, "
                                  "red up and to the left of blue"},
              "unit": "per cent of full scale, on the picture's own display values"}
    if params.get("reference"):
        before = numbers(_open(str(params["reference"])))
        report["reference"] = before
        report["change"] = {f"{group}.{key}": round(report[group][key] - before[group][key], 5)
                            for group in ("luma", "clipped", "saturation") for key in before[group]}
        report["change"]["palette.colours"] = report["palette"]["colours"] - before["palette"]["colours"]
        report["palette_distance"] = {"to_reference": palette_distance(report["palette"], before["palette"]),
                                      "from_reference": palette_distance(before["palette"], report["palette"])}
    if style:
        report["signature"] = signature_checks(report, style)
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(scopes(pixels)).save(OUT / "scopes.png")
    (OUT / "grade.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"black_point": report["luma"]["black_point"], "white_point": report["luma"]["white_point"],
            "saturation": report["saturation"]["mean"],
            **({"signature": report["signature"]["verdict"]} if style else {})}
