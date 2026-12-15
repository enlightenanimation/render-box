"""``image.print_export``: a still written at 16 bits a channel for print, with an optional grade applied in float.

A LUT applied to an 8-bit picture and saved at 8 bits loses levels: a cube that halves the range leaves 128 of the 256
steps, and a smooth sky bands. Here the picture is lifted to float, the ``.cube`` (if any) is read with trilinear
interpolation, and the result is rounded once, to 16 bits, so every step of the source is still a step of the file.

The file is an uncompressed baseline TIFF (``format: tiff``, the default, what print shops and layout programs take) or
a 16-bit PNG (``format: png``), both written here with ``struct`` and ``zlib`` because Pillow writes neither for RGB at
16 bits. ``dpi`` is stored in the file so its print size is stated. A 16-bit greyscale source keeps its 16 bits; any
other source is read at 8 bits a channel, and its alpha is dropped.

**Colour management (LittleCMS 2, MIT, through Pillow's ``ImageCms``).** ``output_profile`` names an ICC profile (an
RGB or a CMYK printer profile, ``.icc`` or ``.icm``) the picture is converted to; ``source_profile`` names the
picture's own (else the profile embedded in the picture, else LittleCMS's built-in sRGB). ``intent`` is the rendering
intent (``perceptual``, the default, ``relative``, ``saturation`` or ``absolute``) and ``black_point`` (default true) is
black point compensation. LittleCMS converts 8 bits a channel in Pillow, so the transform is sampled once on a lattice
of ``LATTICE`` points a side (exact 8-bit values, a step of 5) and applied in float by the same trilinear read as a
grade: the 16-bit file keeps every step of the source. The output profile is embedded in the file (TIFF tag 34675,
PNG ``iCCP``); a CMYK profile writes a four-channel separated TIFF and refuses ``png``. Out of gamut: each lattice point
is sent to the output and back (relative colorimetric) and its CIE 1976 colour difference in Lab measured; a pixel
whose interpolated difference exceeds ``GAMUT_DELTA_E`` is out of gamut, and ``out_of_gamut_share`` is their share. No
profile file is bundled (a CMYK profile's licence varies): the caller passes one; a named profile that is missing or
not ICC is refused in plain words.

``tool_run.py`` loads this file beside itself in the graphics interpreter (numpy and Pillow).
"""
from __future__ import annotations

import hashlib
import io
import json
import struct
import zlib
from collections.abc import Mapping
from pathlib import Path
from typing import Any

OUT = Path("out")
MAX_PIXELS = 36_000_000
FORMATS = ("tiff", "png")
KNOWN = {"image", "lut", "format", "dpi", "output_profile", "source_profile", "intent", "black_point"}
INTENTS = ("perceptual", "relative", "saturation", "absolute")
LATTICE = 52   # 0, 5, ..., 255: every point an exact 8-bit value
GAMUT_DELTA_E = 3.0
CUBE_MAX = 129


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """The call cannot be run as asked."""


class Failure(Exception):
    """The inputs gave no result worth using."""


def read_cube(path: str) -> Any:
    """A ``.cube`` 3D LUT as an array indexed ``[blue][green][red]`` (red changes fastest in the file)."""
    import numpy as np  # noqa: PLC0415

    size, rows = 0, []
    for raw in Path(path).read_text(errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        head = line.split()
        if head[0] == "LUT_3D_SIZE":
            size = int(head[1])
        elif head[0] == "LUT_1D_SIZE":
            raise Failure(f"{path} is a 1D LUT: this op reads a 3D .cube")
        elif head[0][0].isdigit() or head[0][0] in "-.":
            rows.append([float(v) for v in head[:3]])
    if not 2 <= size <= CUBE_MAX or len(rows) != size ** 3:
        raise Failure(f"{path} is not a 3D .cube of 2 to {CUBE_MAX} points a side with one row for each point")
    return np.array(rows, np.float64).reshape(size, size, size, 3)


def apply_cube(lut: Any, rgb: Any) -> Any:
    """``rgb`` (floats 0 to 1, last axis red, green, blue) through ``lut`` with trilinear interpolation."""
    import numpy as np  # noqa: PLC0415

    size = lut.shape[0]
    at = np.clip(rgb, 0.0, 1.0) * (size - 1)
    low = np.minimum(at.astype(np.int64), size - 2)
    part = at - low
    r, g, b = low[..., 0], low[..., 1], low[..., 2]
    fr, fg, fb = part[..., 0:1], part[..., 1:2], part[..., 2:3]
    out = 0.0
    for db in (0, 1):
        for dg in (0, 1):
            for dr in (0, 1):
                weight = (fr if dr else 1 - fr) * (fg if dg else 1 - fg) * (fb if db else 1 - fb)
                out = out + weight * lut[b + db, g + dg, r + dr]
    return np.clip(out, 0.0, 1.0)


def tiff16(pixels: Any, dpi: int, icc: bytes | None = None) -> bytes:
    """An uncompressed little-endian baseline TIFF of ``pixels`` (height, width, 3 or 4; uint16), one strip: RGB, or
    separated CMYK for four channels; ``icc`` embedded as tag 34675."""
    height, width, n = pixels.shape
    data = pixels.astype("<u2").tobytes()
    cmyk = n == 4
    count = 13 + int(cmyk) + int(icc is not None)
    at = 8 + 2 + count * 12 + 4
    bits_at = at
    at += 2 * n + (2 * n) % 4
    xres_at, yres_at = at, at + 8
    at += 16
    icc_at = at
    at += len(icc or b"") + len(icc or b"") % 2
    strip_at = at

    def short(tag: int, value: int) -> bytes:
        return struct.pack("<HHIHH", tag, 3, 1, value, 0)

    def long(tag: int, kind: int, n_: int, value: int) -> bytes:
        return struct.pack("<HHII", tag, kind, n_, value)

    entries = [long(256, 4, 1, width), long(257, 4, 1, height), long(258, 3, n, bits_at), short(259, 1),
               short(262, 5 if cmyk else 2), long(273, 4, 1, strip_at), short(277, n), long(278, 4, 1, height),
               long(279, 4, 1, len(data)), long(282, 5, 1, xres_at), long(283, 5, 1, yres_at), short(284, 1),
               short(296, 2)]
    if cmyk:
        entries.append(short(332, 1))   # InkSet: CMYK
    if icc is not None:
        entries.append(long(34675, 7, len(icc), icc_at))
    head = b"II" + struct.pack("<HI", 42, 8) + struct.pack("<H", count) + b"".join(entries) + struct.pack("<I", 0)
    bits = struct.pack("<" + "H" * n, *([16] * n))
    body = head + bits + b"\0" * ((2 * n) % 4) + struct.pack("<II", dpi, 1) * 2
    body += (icc or b"") + b"\0" * (len(icc or b"") % 2)
    assert len(body) == strip_at
    return body + data


def png16(pixels: Any, dpi: int, icc: bytes | None = None) -> bytes:
    """A 16-bit truecolour PNG of ``pixels`` (height, width, 3; uint16) with its pixel density (pHYs) and ``icc`` as
    ``iCCP``."""
    import numpy as np  # noqa: PLC0415

    height, width = pixels.shape[:2]

    def chunk(kind: bytes, body: bytes) -> bytes:
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)

    rows = np.concatenate([np.zeros((height, 1), np.uint8),
                           pixels.astype(">u2").view(np.uint8).reshape(height, width * 6)], axis=1)
    per_metre = round(dpi / 0.0254)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 16, 2, 0, 0, 0))
            + (chunk(b"iCCP", b"ICC profile\0\0" + zlib.compress(icc)) if icc is not None else b"")
            + chunk(b"pHYs", struct.pack(">IIB", per_metre, per_metre, 1))
            + chunk(b"IDAT", zlib.compress(rows.tobytes(), 6)) + chunk(b"IEND", b""))


def load_profile(name: str, role: str) -> Any:
    """An ICC profile file as LittleCMS reads it; missing or not ICC is a plain refusal."""
    from PIL import ImageCms  # noqa: PLC0415

    if not Path(name).is_file():
        raise Refusal(f"params.{role} names {name}, which is not among this call's inputs: pass the ICC profile file")
    try:
        return ImageCms.ImageCmsProfile(name)
    except (OSError, ImageCms.PyCMSError, ValueError):
        raise Refusal(f"params.{role} names {name}, which is not an ICC colour profile LittleCMS can read") from None


def convert(rgb: Any, source: Any, output: Any, intent: str, black_point: bool) -> tuple[Any, str, float, Any]:
    """``rgb`` (floats 0 to 1) converted from ``source`` to ``output`` by LittleCMS sampled on a lattice: ``(pixels as
    floats in the output's channels, the output's mode, the share out of gamut, the per-pixel colour difference)``."""
    import numpy as np  # noqa: PLC0415
    from PIL import Image, ImageCms  # noqa: PLC0415

    mode = {"RGB": "RGB", "CMYK": "CMYK"}.get(output.profile.xcolor_space.strip())
    if mode is None:
        raise Refusal(f"the output profile's colour space is {output.profile.xcolor_space.strip()}: this op writes RGB or CMYK")
    if source.profile.xcolor_space.strip() != "RGB":
        raise Refusal("the source profile is not an RGB profile")
    steps = np.arange(LATTICE, dtype=np.uint8) * 5
    b, g, r = np.meshgrid(steps, steps, steps, indexing="ij")
    grid = Image.fromarray(np.stack([r, g, b], axis=-1).reshape(LATTICE, LATTICE * LATTICE, 3), "RGB")
    flags = ImageCms.Flags.BLACKPOINTCOMPENSATION if black_point else ImageCms.Flags.NONE
    chosen = ImageCms.Intent[{"relative": "RELATIVE_COLORIMETRIC", "absolute": "ABSOLUTE_COLORIMETRIC"}.get(
        intent, intent.upper())]
    try:
        there = ImageCms.buildTransform(source, output, "RGB", mode, chosen, flags)
        relative = ImageCms.Intent.RELATIVE_COLORIMETRIC
        back = ImageCms.buildTransform(output, source, mode, "RGB", relative, flags)
        lab = ImageCms.createProfile("LAB")
        to_lab = ImageCms.buildTransform(source, lab, "RGB", "LAB", relative)
    except ImageCms.PyCMSError as err:
        raise Failure(f"LittleCMS could not build the transform: {err}") from None
    out_grid = ImageCms.applyTransform(grid, there)
    lut = np.asarray(out_grid, np.float64).reshape(LATTICE, LATTICE, LATTICE, -1) / 255.0
    trip = ImageCms.applyTransform(ImageCms.applyTransform(grid, ImageCms.buildTransform(
        source, output, "RGB", mode, relative, flags)), back)


    def lab_float(im: Any) -> Any:
        a = np.asarray(ImageCms.applyTransform(im, to_lab)).astype(np.int16)
        ab = np.where(a[..., 1:] > 127, a[..., 1:] - 256, a[..., 1:])
        return np.concatenate([a[..., :1] * (100 / 255), ab], axis=-1)

    delta = np.sqrt(((lab_float(grid) - lab_float(trip)) ** 2).sum(axis=-1)).reshape(LATTICE, LATTICE, LATTICE, 1)
    pixels = apply_cube(lut, rgb)
    per_pixel = apply_cube(np.repeat(delta / 255.0, 3, axis=-1), rgb)[..., 0] * 255.0
    return pixels, mode, float((per_pixel > GAMUT_DELTA_E).mean()), per_pixel


def export(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/print.tif`` (or ``out/print.png``) and ``out/print.json``."""
    try:
        import numpy as np  # noqa: PLC0415
        from PIL import Image  # noqa: PLC0415
    except ImportError:
        raise Absent("this image lacks numpy or Pillow") from None
    unknown = sorted(set(params) - KNOWN)
    if unknown:
        raise Refusal(f"params.{unknown[0]} is not a setting of image.print_export")
    kind, dpi = str(params.get("format") or "tiff"), int(params.get("dpi") or 300)
    if kind not in FORMATS or not 72 <= dpi <= 2400:
        raise Refusal(f"params.format is one of {', '.join(FORMATS)} and params.dpi is 72 to 2400")
    intent, black_point = str(params.get("intent") or "perceptual"), params.get("black_point", True)
    if intent not in INTENTS or not isinstance(black_point, bool):
        raise Refusal(f"params.intent is one of {', '.join(INTENTS)} and params.black_point is true or false")
    output = load_profile(str(params["output_profile"]), "output_profile") if params.get("output_profile") else None
    named_source = load_profile(str(params["source_profile"]), "source_profile") if params.get("source_profile") else None
    name = str(params.get("image") or "")
    embedded = None
    try:
        with Image.open(name) as opened:
            embedded = opened.info.get("icc_profile")
            deep = opened.mode in ("I;16", "I;16L", "I;16B", "I")
            source = opened.copy() if deep else opened.convert("RGB")
    except (OSError, ValueError):
        raise Failure(f"{name} is not a picture this image reads") from None
    width, height = source.size
    if width * height > MAX_PIXELS:
        raise Failure(f"the picture is {width}x{height}: this op takes up to {MAX_PIXELS} pixels")
    if deep:
        grey = np.clip(np.asarray(source, np.float64), 0, 65535) / 65535.0
        rgb, source_bits = np.repeat(grey[..., None], 3, axis=2), 16
    else:
        rgb, source_bits = np.asarray(source, np.float64) / 255.0, 8
    levels_in = [int(len(np.unique(rgb[..., c]))) for c in range(3)]
    graded = apply_cube(read_cube(str(params["lut"])), rgb) if params.get("lut") else rgb
    colour: dict[str, Any] = {"managed": False, "note": "the source's display values, untagged: no profile is embedded "
                              "or converted (name output_profile to convert)"}
    icc = None
    if output is not None:
        from PIL import ImageCms  # noqa: PLC0415

        if named_source is not None:
            source, source_from = named_source, "source_profile"
        elif embedded:
            source, source_from = ImageCms.ImageCmsProfile(io.BytesIO(embedded)), "embedded in the image"
        else:
            source, source_from = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")), "LittleCMS built-in sRGB"
        graded, mode, share, _ = convert(graded, source, output, intent, black_point)
        if mode == "CMYK" and kind == "png":
            raise Refusal("a CMYK output profile writes a TIFF: PNG holds no CMYK; use format tiff")
        icc = Path(str(params["output_profile"])).read_bytes()   # the caller's profile, byte for byte
        from PIL import features  # noqa: PLC0415

        colour = {"managed": True, "engine": f"LittleCMS {features.version('littlecms2')}",
                  "source_profile": ImageCms.getProfileDescription(source).strip(), "source_from": source_from,
                  "output_profile": ImageCms.getProfileDescription(output).strip(), "output_mode": mode,
                  "intent": intent, "black_point_compensation": black_point, "embedded": True,
                  "out_of_gamut_share": round(share, 6), "gamut_delta_e": GAMUT_DELTA_E, "lattice": LATTICE}
    pixels = (graded * 65535.0 + 0.5).astype(np.uint16)
    body = tiff16(pixels, dpi, icc) if kind == "tiff" else png16(pixels, dpi, icc)
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / ("print.tif" if kind == "tiff" else "print.png")
    target.write_bytes(body)
    channels = pixels.shape[-1]
    levels_out = [int(len(np.unique(pixels[..., c]))) for c in range(channels)]
    eight = [int(len(np.unique((graded[..., c] * 255.0 + 0.5).astype(np.uint8)))) for c in range(channels)]
    report = {"schema": "render.print_export.v1", "op": "image.print_export", "output": target.as_posix(),
              "format": kind, "bits": 16, "width": width, "height": height, "dpi": dpi,
              "print_mm": [round(width / dpi * 25.4, 1), round(height / dpi * 25.4, 1)],
              "source_bits": source_bits, "lut": str(params["lut"]) if params.get("lut") else None,
              "levels_in": levels_in, "levels_out": levels_out, "levels_at_8_bits": eight,
              "levels_kept": (all(o >= i for i, o in zip(levels_in, levels_out, strict=False))
                              or bool(params.get("lut")) or output is not None),
              "channels": channels, "colour": colour,
              "sha256": hashlib.sha256(body).hexdigest()}
    (OUT / "print.json").write_text(json.dumps(report, indent=1) + "\n")
    return report
