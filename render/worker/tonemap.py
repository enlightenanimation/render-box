"""``image.tonemap``: Tony McMapface (Tomasz Stachowiak, MIT or Apache-2.0), a display transform from scene-linear
Rec.709 light to an sRGB picture, applied to EXR frames on CPU with NumPy.

The transform is the publisher's 48x48x48 LUT (``shader/tony_mc_mapface.dds``, RGB9E5) sampled exactly as its shader
samples it: ``encoded = x / (x + 1)``, aligned to texel centres, trilinear, and the sRGB OETF after, since the LUT's
output is display-linear. exposure (stops) scales the light first. Alpha, when the EXR has it, is kept as it is.
"""
from __future__ import annotations

import json
import struct
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
DIMS = 48
HEADER = 4 + 124 + 20           # "DDS ", DDS_HEADER, DDS_HEADER_DXT10
DXGI_R9G9B9E5 = 67


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The input gave no result worth using."""


def read_lut(path: str):
    """The LUT as float32 [b][g][r][rgb] from the publisher's DDS (a DX10 header naming RGB9E5, 48 a side)."""
    import numpy as np
    data = Path(path).read_bytes()
    if data[:4] != b"DDS " or data[84:88] != b"DX10":
        raise Failure("the Tony McMapface LUT is not a DX10 DDS file")
    height, width = struct.unpack_from("<II", data, 12)
    depth = struct.unpack_from("<I", data, 24)[0]
    fmt = struct.unpack_from("<I", data, 128)[0]
    if (width, height, depth, fmt) != (DIMS, DIMS, DIMS, DXGI_R9G9B9E5) or len(data) != HEADER + DIMS ** 3 * 4:
        raise Failure(f"the LUT is {width}x{height}x{depth} format {fmt}, not 48 a side in RGB9E5")
    v = np.frombuffer(data, dtype="<u4", offset=HEADER).astype(np.int64)
    scale = np.exp2((v >> 27).astype(np.float64) - 15 - 9)
    rgb = np.stack([(v & 0x1FF), (v >> 9) & 0x1FF, (v >> 18) & 0x1FF], axis=-1) * scale[:, None]
    return rgb.reshape(DIMS, DIMS, DIMS, 3).astype(np.float32)


def apply(lut, stimulus):
    """Display-linear sRGB for scene-linear stimulus (..., 3), as the publisher's shader samples the LUT."""
    import numpy as np
    x = np.clip(np.nan_to_num(np.asarray(stimulus, dtype=np.float32), nan=0.0, posinf=6.5e4), 0.0, None)
    pos = (x / (x + 1.0)) * (DIMS - 1)
    i0 = np.clip(np.floor(pos).astype(np.int32), 0, DIMS - 2)
    f = pos - i0
    r0, g0, b0 = i0[..., 0], i0[..., 1], i0[..., 2]
    fr, fg, fb = f[..., 0:1], f[..., 1:2], f[..., 2:3]
    out = 0.0
    for db, wb in ((0, 1 - fb), (1, fb)):
        for dg, wg in ((0, 1 - fg), (1, fg)):
            for dr, wr in ((0, 1 - fr), (1, fr)):
                out = out + lut[b0 + db, g0 + dg, r0 + dr] * (wb * wg * wr)
    return out


def srgb_oetf(linear):
    import numpy as np
    c = np.clip(linear, 0.0, 1.0)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def read_exr(path: str):
    """(rgb float32 HxWx3, alpha or None) from an EXR, through OpenEXR's own reader."""
    try:
        import OpenEXR
    except ImportError:
        raise Absent("this image carries no OpenEXR Python reader") from None
    with OpenEXR.File(path) as f:
        channels = f.channels()
        if "RGB" in channels:
            rgb = channels["RGB"].pixels[..., :3]
        elif all(c in channels for c in "RGB"):
            import numpy as np
            rgb = np.stack([channels[c].pixels for c in "RGB"], axis=-1)
        elif "RGBA" in channels:
            rgb = channels["RGBA"].pixels[..., :3]
        else:
            raise Refusal(f"{Path(path).name} has no R, G and B channels (it has {sorted(channels)[:8]})")
        alpha = channels["RGBA"].pixels[..., 3] if "RGBA" in channels else (channels["A"].pixels if "A" in channels else None)
    return rgb.astype("float32"), alpha


def tonemap(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    import numpy as np
    from PIL import Image
    unknown = set(params) - {"frames", "exposure", "bits"}
    if unknown:
        raise Refusal(f"image.tonemap takes frames, exposure and bits, not {sorted(unknown)}")
    lut_path = tools.get("tony-lut")
    if not lut_path or not Path(lut_path).is_file():
        raise Absent("this image carries no Tony McMapface LUT")
    frames = params["frames"] if isinstance(params["frames"], list) else [params["frames"]]
    exposure = float(params.get("exposure", 0.0))
    bits = int(params.get("bits", 8))
    lut = read_lut(lut_path)
    (OUT / "frames").mkdir(parents=True, exist_ok=True)
    report = []
    for n, name in enumerate(frames, 1):
        rgb, alpha = read_exr(name)
        shown = srgb_oetf(apply(lut, rgb * (2.0 ** exposure)))
        top = 65535 if bits == 16 else 255
        pixels = np.round(shown * top).astype(np.uint16 if bits == 16 else np.uint8)
        if alpha is not None:
            a = np.round(np.clip(alpha, 0, 1) * top).astype(pixels.dtype)[..., None]
            pixels = np.concatenate([pixels, a], axis=-1)
        target = OUT / "frames" / f"frame_{n:04d}.png"
        if bits == 16:
            import subprocess  # Pillow writes 16-bit RGB poorly: FFmpeg writes rgb48/rgba64 PNG from raw
            fmt = "rgba64le" if pixels.shape[-1] == 4 else "rgb48le"
            subprocess.run([tools["ffmpeg"], "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", fmt, "-s",
                            f"{pixels.shape[1]}x{pixels.shape[0]}", "-i", "-", str(target)],
                           input=pixels.astype("<u2").tobytes(), check=True)
        else:
            Image.fromarray(pixels).save(target)
        lum = 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]
        report.append({"frame": target.name, "source": Path(name).name, "scene_peak": round(float(lum.max()), 3),
                       "clipped_share": round(float((shown >= 1.0 - 1e-6).any(axis=-1).mean()), 5)})
    (OUT / "tonemap.json").write_text(json.dumps({"transform": "Tony McMapface", "exposure": exposure, "bits": bits,
                                                  "frames": report}, indent=1))
    return {"frames": len(report)}
