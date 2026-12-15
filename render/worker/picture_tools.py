"""``sprite.pack`` and ``image.dither``: an atlas with the data file a game engine reads, and pictures reduced to a
palette with a named dither, in numpy and Pillow, no other package.

``tool_run.py`` loads this file beside itself in the graphics interpreter (numpy and Pillow) and calls ``pack`` or
``dither`` with the call's params. Each writes under ``out/`` and returns the notes the call answers with. ``Refusal`` is a call that cannot
be run as asked; ``Failure`` is a set of pictures that gave no result worth using. ``Absent`` is never raised here (the
graphics interpreter is in every image) and exists because ``tool_run.verb_beside`` names it.

The atlas is one page. Each picture is trimmed to its opaque box (unless ``trim`` is off), pictures whose trimmed pixels
are identical share one place, and the places are laid on shelves, tallest first, at the narrowest width whose height
fits. Around each place ``extrude`` pixels repeat the picture's own edge, so a renderer that samples half a pixel
outside a sprite reads the sprite's colour and never its neighbour's; ``padding`` clear pixels follow. Every place is
then read back out of the finished atlas and compared with its picture: a pack that does not return its pictures fails.

A dither here is a fixed pattern or an error diffusion. The ordered methods (``bayer2``, ``bayer4``, ``bayer8`` and
``halftone``, a clustered dot) mix a pixel's two nearest palette colours by a threshold that depends only on where the
pixel is: the pattern does not move, so frames of an animation stay steady. ``floyd_steinberg`` is Pillow's own error
diffusion, which carries each pixel's error to its neighbours: finer on a still, but it shimmers from frame to frame.
``none`` takes the nearest palette colour and nothing else. Nearness is measured in sRGB with the eye's weights.
"""
from __future__ import annotations

import json
import math
from collections.abc import Mapping
from pathlib import Path
from typing import Any

OUT = Path("out")
#: The most pictures one atlas takes.
PACK_FRAMES_MAX = 512
#: The dithers by name; the ordered ones keep their pattern still from frame to frame.
ORDERED = ("bayer2", "bayer4", "bayer8", "halftone")
METHODS = (*ORDERED, "floyd_steinberg", "none")
#: The eye's weights for red, green and blue when two colours are compared (Rec. 601 luma).
EYE = (0.299, 0.587, 0.114)


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The pictures gave no result worth using."""


def shelves(sizes: list[tuple[int, int]], width: int) -> tuple[list[tuple[int, int]], int]:
    """Where each ``(w, h)`` goes on shelves ``width`` wide, in the order given: the places and the height used."""
    places, x, y, shelf = [], 0, 0, 0
    for w, h in sizes:
        if x and x + w > width:
            x, y, shelf = 0, y + shelf, 0
        places.append((x, y))
        x, shelf = x + w, max(shelf, h)
    return places, y + shelf


def layout(sizes: list[tuple[int, int]], side_max: int) -> tuple[int, int, list[tuple[int, int]]]:
    """The atlas ``(width, height, places)`` for cells of ``sizes`` (already tallest first): the squarest shelf layout
    that fits ``side_max``, found by widening from the square root of the cells' area."""
    widest = max(w for w, _ in sizes)
    if widest > side_max or max(h for _, h in sizes) > side_max:
        raise Failure(f"one picture needs {widest}x{max(h for _, h in sizes)} px with its border: more than max_size "
                      f"{side_max}. Raise max_size or scale the picture down")
    width = max(widest, min(side_max, int(math.ceil(math.sqrt(sum(w * h for w, h in sizes))))))
    while True:
        places, height = shelves(sizes, width)
        if height <= side_max:
            return max(x + w for (x, _), (w, _) in zip(places, sizes)), height, places
        if width >= side_max:
            raise Failure(f"{len(sizes)} pictures do not fit one {side_max}x{side_max} atlas (they need about "
                          f"{side_max}x{height}): raise max_size, or pack them as two calls")
        width = min(side_max, int(math.ceil(width * 1.2)))


def pack(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/atlas.png``, ``out/atlas.json`` and ``out/pack.json`` for ``params.frames``."""
    from PIL import Image  # noqa: PLC0415 - the gfx interpreter's

    names = [str(name) for name in params["frames"]]
    padding = int(params.get("padding", 1))
    extrude = int(params.get("extrude", 1))
    trim = params.get("trim", True) is not False
    side_max = int(params.get("max_size") or 2048)
    border = extrude + padding
    arts: list[dict[str, Any]] = []
    unique: dict[bytes, int] = {}
    for name in names:
        try:
            with Image.open(name) as picture:
                picture = picture.convert("RGBA")
        except (OSError, ValueError) as error:
            raise Failure(f"{name} is not a picture this image reads: {error}") from None
        box = picture.getchannel("A").getbbox() if trim else None
        if trim and box is None:
            box = (0, 0, 1, 1)                                   # a wholly clear picture keeps one clear pixel
        cut = picture.crop(box) if box else picture
        key = bytes(f"{cut.width}x{cut.height}:", "ascii") + cut.tobytes()
        arts.append({"name": name, "source": picture.size, "box": box or (0, 0, *picture.size), "cut": cut,
                     "cell": unique.setdefault(key, len(unique))})
    owners: dict[int, Any] = {}
    for art in arts:
        owners.setdefault(art["cell"], art["cut"])
    order = sorted(owners, key=lambda cell: (-owners[cell].height, -owners[cell].width, cell))
    sizes = [(owners[cell].width + 2 * border, owners[cell].height + 2 * border) for cell in order]
    width, height, places = layout(sizes, side_max)
    if params.get("power_of_two"):
        width, height = (1 << max(0, (side - 1).bit_length()) for side in (width, height))
    atlas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    at: dict[int, tuple[int, int]] = {}
    for cell, (x, y) in zip(order, places):
        cut = owners[cell]
        left, top = x + border, y + border
        if extrude:
            # the picture stretched over its extruded box by its own edge pixels, then the picture itself on top
            grown = Image.new("RGBA", (cut.width + 2 * extrude, cut.height + 2 * extrude))
            grown.paste(cut.crop((0, 0, cut.width, 1)).resize((cut.width, extrude)), (extrude, 0))
            grown.paste(cut.crop((0, cut.height - 1, cut.width, cut.height)).resize((cut.width, extrude)),
                        (extrude, extrude + cut.height))
            grown.paste(cut, (extrude, extrude))
            for column, source in ((0, extrude), (extrude + cut.width, extrude + cut.width - 1)):
                strip = grown.crop((source, 0, source + 1, grown.height)).resize((extrude, grown.height))
                grown.paste(strip, (column, 0))
            atlas.paste(grown, (left - extrude, top - extrude))
        else:
            atlas.paste(cut, (left, top))
        at[cell] = (left, top)
    rows, wrong = [], []
    for art in arts:
        cut, (left, top) = art["cut"], at[art["cell"]]
        if atlas.crop((left, top, left + cut.width, top + cut.height)).tobytes() != cut.tobytes():
            wrong.append(art["name"])
        rows.append((art["name"], {
            "frame": {"x": left, "y": top, "w": cut.width, "h": cut.height}, "rotated": False,
            "trimmed": cut.size != art["source"],
            "spriteSourceSize": {"x": art["box"][0], "y": art["box"][1], "w": cut.width, "h": cut.height},
            "sourceSize": {"w": art["source"][0], "h": art["source"][1]}}))
    if wrong:
        raise Failure(f"the atlas does not return {len(wrong)} of its pictures unchanged ({wrong[0]}): not written")
    meta = {"app": "Render Box sprite.pack", "version": "1", "image": "atlas.png", "format": "RGBA8888",
            "size": {"w": width, "h": height}, "scale": "1"}
    listed = str(params.get("format") or "json_hash") == "json_array"
    frames: Any = [{"filename": name, **row} for name, row in rows] if listed else dict(rows)
    OUT.mkdir(exist_ok=True)
    atlas.save(OUT / "atlas.png")
    (OUT / "atlas.json").write_text(json.dumps({"frames": frames, "meta": meta}, indent=1))
    fill = sum(owners[cell].width * owners[cell].height for cell in order) / float(width * height)
    (OUT / "pack.json").write_text(json.dumps({
        "op": "sprite.pack", "frames": len(arts), "places": len(order), "shared": len(arts) - len(order),
        "width": width, "height": height, "fill": round(fill, 4), "padding": padding, "extrude": extrude,
        "trim": trim, "format": "json_array" if listed else "json_hash", "read_back": "every frame equal"}, indent=1))
    return {"frames": len(arts), "width": width, "height": height, "fill": round(fill, 3)}


def bayer(size: int) -> Any:
    """The ``size`` x ``size`` Bayer matrix (2, 4 or 8), each threshold in the open interval 0 to 1."""
    import numpy as np  # noqa: PLC0415

    matrix = np.zeros((1, 1))
    while matrix.shape[0] < size:
        matrix = np.block([[4 * matrix, 4 * matrix + 2], [4 * matrix + 3, 4 * matrix + 1]])
    return (matrix + 0.5) / matrix.size


def clustered(cell: int) -> Any:
    """A ``cell`` x ``cell`` clustered-dot matrix: thresholds rise with distance from the cell's centre, so a tone
    becomes one round dot a cell whose size is the tone. Each threshold is in the open interval 0 to 1."""
    import numpy as np  # noqa: PLC0415

    axis = np.arange(cell) - (cell - 1) / 2.0
    distance = np.hypot(*np.meshgrid(axis, axis))
    # ties between pixels the same distance out are broken by angle, so every threshold is distinct
    angle = np.arctan2(*np.meshgrid(axis, axis))
    rank = np.lexsort((angle.ravel(), distance.ravel())).argsort().reshape(cell, cell)
    return (rank + 0.5) / rank.size


def choose(pixels: Any, palette: Any, thresholds: Any, strength: float) -> Any:
    """For each row of ``pixels`` (n x 3, 0 to 255) the index of the ``palette`` row it becomes.

    A pixel is a mix of its two nearest palette colours, by the eye's weights. ``u`` is how far it lies from the darker
    of the two towards the lighter, and it takes the lighter where ``u`` is over its threshold (n values in 0 to 1, or
    None for no pattern). So a tone a quarter of the way up is the lighter colour on a quarter of the pattern, a pixel
    that is a palette colour stays that colour, and nothing is pushed to a third colour. ``strength`` pulls every
    threshold towards one half: at 0 each pixel takes its nearest colour."""
    import numpy as np  # noqa: PLC0415

    weights = np.sqrt(np.array(EYE))
    colours, light = palette * weights, palette @ np.array(EYE)
    out = np.empty(len(pixels), np.int64)
    for start in range(0, len(pixels), 1 << 18):                    # in blocks: a 4K frame times 64 colours is too much at once
        block = pixels[start: start + (1 << 18)] * weights
        distance = ((block[:, None, :] - colours[None, :, :]) ** 2).sum(axis=2)
        pair = np.argpartition(distance, 1, axis=1)[:, :2]
        swap = light[pair[:, 0]] > light[pair[:, 1]]
        low = np.where(swap, pair[:, 1], pair[:, 0])
        high = np.where(swap, pair[:, 0], pair[:, 1])
        span = colours[high] - colours[low]
        u = ((block - colours[low]) * span).sum(axis=1) / np.maximum((span ** 2).sum(axis=1), 1e-9)
        limit = 0.5 if thresholds is None else 0.5 + (thresholds[start: start + len(block)] - 0.5) * strength
        out[start: start + len(block)] = np.where(u > limit, high, low)
    return out


def dither(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/dither.png`` (or ``out/frames/0001.png`` and on) and ``out/dither.json`` for ``params.frames``."""
    import numpy as np  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415 - the gfx interpreter's

    names = [str(name) for name in params["frames"]]
    method = str(params.get("method") or "bayer4")
    strength = float(params.get("strength", 1.0))
    scale = int(params.get("scale") or 1)
    colours = [str(c) for c in (params.get("palette") or ["#000000", "#ffffff"])]
    palette = np.array([[int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)] for c in colours], np.float64)
    if method.startswith("bayer"):
        pattern = bayer(int(method[5:]))
    elif method == "halftone":
        pattern = 1.0 - clustered(int(params.get("cell") or 6))     # a dark dot at each cell's centre, as ink on paper
    else:
        pattern = None
    flat = Image.new("P", (1, 1))
    flat.putpalette([int(v) for v in palette.ravel()] + [int(v) for v in palette[0]] * (256 - len(palette)))
    arts, used, sizes = [], set(), set()
    for name in names:
        try:
            with Image.open(name) as picture:
                picture = picture.convert("RGBA")
        except (OSError, ValueError) as error:
            raise Failure(f"{name} is not a picture this image reads: {error}") from None
        sizes.add(picture.size)
        if len(sizes) > 1:
            raise Failure("the frames are not one size: give frames of one size")
        small = picture if scale == 1 else picture.resize(
            (max(1, picture.width // scale), max(1, picture.height // scale)), Image.Resampling.BOX)
        rgb = np.asarray(small.convert("RGB"), np.float64)
        if method == "floyd_steinberg":
            index = np.asarray(small.convert("RGB").quantize(palette=flat, dither=Image.Dither.FLOYDSTEINBERG))
            index = np.where(index >= len(palette), 0, index)        # the palette's unused entries repeat its first colour
        else:
            thresholds = None
            if pattern is not None:
                tiles = (-(-rgb.shape[0] // pattern.shape[0]), -(-rgb.shape[1] // pattern.shape[1]))
                thresholds = np.tile(pattern, tiles)[: rgb.shape[0], : rgb.shape[1]].ravel()
            index = choose(rgb.reshape(-1, 3), palette, thresholds, strength).reshape(rgb.shape[:2])
        used.update(int(i) for i in np.unique(index))
        art = Image.fromarray(palette[index].astype(np.uint8)).convert("RGBA")
        art.putalpha(small.getchannel("A").point(lambda a: 255 if a >= 128 else 0))
        if scale > 1:
            art = art.resize((art.width * scale, art.height * scale), Image.Resampling.NEAREST)
        arts.append(art)
    OUT.mkdir(exist_ok=True)
    if len(arts) == 1:
        arts[0].save(OUT / "dither.png")
    else:
        (OUT / "frames").mkdir(exist_ok=True)
        for number, art in enumerate(arts, 1):
            art.save(OUT / "frames" / f"{number:04d}.png")
    (OUT / "dither.json").write_text(json.dumps({
        "op": "image.dither", "method": method, "frames": len(arts), "width": arts[0].width, "height": arts[0].height,
        "scale": scale, "strength": strength if pattern is not None else None,
        "cell": int(pattern.shape[0]) if pattern is not None else None, "palette": colours,
        "used": [colours[i] for i in sorted(used)], "steady_across_frames": method != "floyd_steinberg"}, indent=1))
    return {"frames": len(arts), "colors": len(used), "method": method}


# -- image.palette_lut ------------------------------------------------------------------------------------------------

LUT_MODES = ("smooth", "nearest")
LUT_SIZES = (17, 33, 65)
LUT_KNOWN = {"palette", "reference", "colors", "mode", "softness", "preserve_luma", "size", "apply", "crf"}
LUT_PICTURES = (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif", ".tif", ".tiff")
#: How far (Oklab distance) a pixel may sit from a palette colour and still count as on the palette: about what an
#: eye just tells apart on a flat patch.
ON_PALETTE = 0.02


def to_oklab(rgb: Any) -> Any:
    """sRGB values 0 to 1 (..., 3) as Oklab (Ottosson 2020)."""
    import numpy as np  # noqa: PLC0415

    linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    lms = np.cbrt(linear @ np.array([[0.4122214708, 0.2119034982, 0.0883024619],
                                     [0.5363325363, 0.6806995451, 0.2817188376],
                                     [0.0514459929, 0.1073969566, 0.6299787005]]))
    return lms @ np.array([[0.2104542553, 1.9779984951, 0.0259040371],
                           [0.7936177850, -2.4285922050, 0.7827717662],
                           [-0.0040720468, 0.4505937099, -0.8086757660]])


def from_oklab(lab: Any) -> Any:
    """Oklab as sRGB values clipped to 0 to 1."""
    import numpy as np  # noqa: PLC0415

    lms = (lab @ np.array([[1.0, 1.0, 1.0],
                           [0.3963377774, -0.1055613458, -0.0894841775],
                           [0.2158037573, -0.0638541728, -1.2914855480]])) ** 3
    linear = np.clip(lms @ np.array([[4.0767416621, -1.2684380046, -0.0041960863],
                                     [-3.3077115913, 2.6097574011, -0.7034186147],
                                     [0.2309699292, -0.3413193965, 1.7076147010]]), 0.0, 1.0)
    return np.where(linear <= 0.0031308, linear * 12.92, 1.055 * linear ** (1 / 2.4) - 0.055)


def build_lut(palette: Any, size: int, mode: str, softness: float, preserve_luma: float) -> Any:
    """The LUT as (size, size, size, 3) sRGB values 0 to 1, indexed [blue, green, red] as a .cube file lists it.
    ``nearest`` gives each lattice colour its nearest palette colour in Oklab; ``smooth`` a mean of the palette
    weighted by nearness, so gradients stay gradients; ``preserve_luma`` moves the result's lightness back toward
    the input's."""
    import numpy as np  # noqa: PLC0415

    axis = np.linspace(0.0, 1.0, size)
    blue, green, red = np.meshgrid(axis, axis, axis, indexing="ij")
    lattice = to_oklab(np.stack([red, green, blue], axis=-1).reshape(-1, 3))
    swatches = to_oklab(palette / 255.0)
    distance = np.linalg.norm(lattice[:, None, :] - swatches[None, :, :], axis=2)
    if mode == "nearest":
        mapped = swatches[distance.argmin(axis=1)]
    else:
        between = np.linalg.norm(swatches[:, None, :] - swatches[None, :, :], axis=2)
        np.fill_diagonal(between, np.inf)
        # Each palette colour pulls by its nearness, measured against the nearest one, so a colour on the palette
        # keeps itself (its neighbours' pull is under a thousandth at softness 1) and one between two is their mix.
        sigma = max(1e-4, 0.25 * softness * float(between.min(axis=1).mean()))
        closest = distance.min(axis=1, keepdims=True)
        weight = np.exp(-(distance ** 2 - closest ** 2) / (2 * sigma * sigma))
        mapped = (weight[:, :, None] * swatches[None, :, :]).sum(axis=1) / weight.sum(axis=1, keepdims=True)
    if preserve_luma > 0:
        mapped = mapped.copy()
        mapped[:, 0] = (1 - preserve_luma) * mapped[:, 0] + preserve_luma * lattice[:, 0]
    return from_oklab(mapped).reshape(size, size, size, 3)


def cube_text(lut: Any, title: str) -> str:
    """The LUT as an Adobe/Resolve .cube file: red changes fastest."""
    size = lut.shape[0]
    rows = "\n".join(f"{r:.6f} {g:.6f} {b:.6f}" for r, g, b in lut.reshape(-1, 3))
    return f'TITLE "{title}"\nLUT_3D_SIZE {size}\nDOMAIN_MIN 0.0 0.0 0.0\nDOMAIN_MAX 1.0 1.0 1.0\n{rows}\n'


def apply_lut(lut: Any, rgb: Any, nearest: bool = False) -> Any:
    """``rgb`` (..., 3) in 0 to 1 through the LUT: trilinear interpolation, or the ``nearest`` lattice point alone,
    which is how a LUT of hard palette steps has to be read (interpolating across a step invents colours between)."""
    import numpy as np  # noqa: PLC0415

    size = lut.shape[0]
    place = np.clip(rgb, 0.0, 1.0) * (size - 1)
    if nearest:
        at = np.rint(place).astype(np.int64)
        return lut[at[..., 2], at[..., 1], at[..., 0]]
    low = np.minimum(place.astype(np.int64), size - 2)
    part = place - low
    r0, g0, b0 = low[..., 0], low[..., 1], low[..., 2]
    fr, fg, fb = part[..., 0:1], part[..., 1:2], part[..., 2:3]
    out = 0.0
    for db in (0, 1):
        for dg in (0, 1):
            for dr in (0, 1):
                share = (fb if db else 1 - fb) * (fg if dg else 1 - fg) * (fr if dr else 1 - fr)
                out = out + share * lut[b0 + db, g0 + dg, r0 + dr]
    return out


def reference_palette(name: str, count: int) -> Any:
    """``count`` colours taken from a picture by median cut (Pillow), most used first."""
    import numpy as np  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415

    try:
        with Image.open(name) as picture:
            small = picture.convert("RGB")
            small.thumbnail((512, 512))
            reduced = small.quantize(colors=count, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    except (OSError, ValueError) as error:
        raise Failure(f"{name} is not a picture this image reads: {error}") from None
    counts = sorted(reduced.getcolors() or [], reverse=True)
    table = reduced.getpalette() or []
    colours = [table[index * 3:index * 3 + 3] for _, index in counts]
    if len(colours) < 2:
        raise Failure(f"{name} holds one colour: a palette is at least two")
    return np.array(colours, np.float64)


def swatch_sheet(lut: Any, palette: Any, nearest: bool = False) -> Any:
    """A picture to judge the LUT by: hue ramps at five lightnesses and a grey ramp, before above after, over the
    palette's chips."""
    import colorsys  # noqa: PLC0415

    import numpy as np  # noqa: PLC0415

    width = 720
    rows = [[colorsys.hls_to_rgb(x / width, light, 0.85) for x in range(width)] for light in (0.2, 0.35, 0.5, 0.65, 0.8)]
    rows.append([(x / (width - 1),) * 3 for x in range(width)])
    before = np.repeat(np.array(rows), 24, axis=0)
    after = apply_lut(lut, before, nearest)
    chips = np.repeat(np.repeat(palette[None, :, :] / 255.0, 36, axis=0), -(-width // len(palette)), axis=1)[:, :width]
    return (np.vstack([before, after, chips]) * 255 + 0.5).astype(np.uint8)


def palette_lut(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``image.palette_lut``: ``out/palette.cube``, ``out/swatch.png`` and ``out/lut.json``, and ``out/applied.png``
    or ``out/applied.mp4`` when ``apply`` names a picture or a clip."""
    import subprocess  # noqa: PLC0415

    import numpy as np  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415

    unknown = sorted(set(params) - LUT_KNOWN)
    if unknown:
        raise Refusal(f"params.{unknown[0]} is not a setting of image.palette_lut")
    mode = str(params.get("mode") or "smooth")
    size = int(params.get("size") or 33)
    if mode not in LUT_MODES or size not in LUT_SIZES:
        raise Refusal(f"params.mode is one of {', '.join(LUT_MODES)} and params.size one of {LUT_SIZES}")
    if params.get("palette"):
        palette = np.array([[int(str(c).lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)] for c in params["palette"]], np.float64)
        source = "palette"
    elif params.get("reference"):
        palette, source = reference_palette(str(params["reference"]), int(params.get("colors") or 8)), "reference"
    else:
        raise Refusal("give params.palette (colours) or params.reference (a picture to take them from)")
    palette = np.array(list(dict.fromkeys(map(tuple, palette.tolist()))), np.float64)
    if len(palette) < 2:
        raise Refusal("the palette holds one colour after repeats are dropped: a palette is at least two")
    softness, keep = float(params.get("softness", 1.0)), float(params.get("preserve_luma", 0.0))
    lut = build_lut(palette, size, mode, softness, keep)
    OUT.mkdir(exist_ok=True)
    (OUT / "palette.cube").write_text(cube_text(lut, f"palette {mode} {len(palette)} colours"))
    Image.fromarray(swatch_sheet(lut, palette, mode == "nearest")).save(OUT / "swatch.png")
    swatches = to_oklab(palette / 255.0)
    entries = to_oklab(lut.reshape(-1, 3))
    nearest = np.linalg.norm(entries[:, None, :] - swatches[None, :, :], axis=2)
    grey = to_oklab(lut[np.arange(size), np.arange(size), np.arange(size)])[:, 0]
    hexes = ["#%02x%02x%02x" % tuple(int(v) for v in colour) for colour in palette]
    report: dict[str, Any] = {
        "schema": "render.palette_lut.v1", "mode": mode, "size": size, "softness": softness, "preserve_luma": keep,
        "palette": hexes, "palette_from": source, "cube": "out/palette.cube",
        "read_with": "nearest" if mode == "nearest" else "tetrahedral or trilinear",
        "lattice_on_palette_share": round(float((nearest.min(axis=1) <= ON_PALETTE).mean()), 4),
        "lattice_unused": [hexes[i] for i in sorted(set(range(len(palette))) - set(nearest.argmin(axis=1).tolist()))],
        "grey_order_kept": bool((np.diff(grey) >= -1e-6).all()),
        "grey_lightness_range": [round(float(grey.min()), 4), round(float(grey.max()), 4)]}
    target = params.get("apply")
    if target:
        name = str(target)
        if name.lower().endswith(LUT_PICTURES):
            try:
                with Image.open(name) as picture:
                    picture = picture.convert("RGBA")
            except (OSError, ValueError) as error:
                raise Failure(f"{name} is not a picture this image reads: {error}") from None
            pixels = np.asarray(picture, np.float64) / 255.0
            mapped = apply_lut(lut, pixels[..., :3], nearest=mode == "nearest")
            done = np.dstack([(mapped * 255 + 0.5).astype(np.uint8), np.asarray(picture)[..., 3]])
            Image.fromarray(done, "RGBA").save(OUT / "applied.png")
            seen = pixels[..., 3] > 0
            away = np.linalg.norm(to_oklab(mapped[seen])[:, None, :] - swatches[None, :, :], axis=2)
            report["applied"] = {"output": "out/applied.png", "width": picture.width, "height": picture.height,
                                 "on_palette_share": round(float((away.min(axis=1) <= ON_PALETTE).mean()), 4),
                                 "use": {hexes[i]: round(float((away.argmin(axis=1) == i).mean()), 4) for i in range(len(palette))}}
        else:
            ffmpeg = tools.get("ffmpeg")
            if not ffmpeg:
                raise Absent("this image carries no FFmpeg")
            listed = subprocess.run([ffmpeg, "-hide_banner", "-encoders"], stdin=subprocess.DEVNULL, capture_output=True, text=True).stdout
            if " libx264 " in listed:
                out, encode = "applied.mp4", ["-c:v", "libx264", "-preset", "medium", "-crf", str(int(params.get("crf", 16))),
                                              "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "copy"]
            elif " libvpx-vp9 " in listed:
                out, encode = "applied.webm", ["-c:v", "libvpx-vp9", "-deadline", "good", "-cpu-used", "2", "-row-mt", "1", "-crf",
                                               str(int(params.get("crf", 28))), "-b:v", "0", "-pix_fmt", "yuv420p", "-c:a", "libopus"]
            else:
                raise Absent("this image carries neither a libx264 nor a libvpx-vp9 encoder")
            ran = subprocess.run([ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-i", name, "-vf",
                                  f"lut3d=file=out/palette.cube:interp={'nearest' if mode == 'nearest' else 'tetrahedral'}", *encode, str(OUT / out)],
                                 stdin=subprocess.DEVNULL, capture_output=True, text=True)
            if ran.returncode != 0:
                raise Failure(f"FFmpeg did not apply the LUT to {name}: {ran.stderr[-300:]}")
            report["applied"] = {"output": f"out/{out}", "measured": False}
    (OUT / "lut.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return {"colours": len(palette), "grey_order_kept": report["grey_order_kept"]}
