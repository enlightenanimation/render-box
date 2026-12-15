"""``image.png_shrink``: a PNG made smaller with oxipng (MIT) and measured to decode to the very same pixels.

oxipng tries PNG filters, bit depths, palettes and deflate settings and keeps the smallest file that holds the same
image, so a sticker or emoji meets a platform's byte limit with nothing redrawn. The call measures the promise: Pillow
decodes the source and the result to RGBA and every value must be equal, or the result is refused. A result that is
not smaller is not used: the source's bytes are kept unchanged.

Runs in the image's graphics Python (pyoxipng, numpy, Pillow).
"""

from __future__ import annotations

import io
import json
from pathlib import Path
from typing import Any, Mapping

#: The chunk sets ``strip`` names: ``safe`` drops metadata but keeps the colour chunks that change how pixels look.
STRIPS = ("none", "safe", "all")


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """The call cannot be run as asked."""


class Failure(Exception):
    """An input gave no answer worth using."""


def _only(params: Mapping[str, Any], allowed: set[str]) -> None:
    unknown = set(params) - allowed
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")


def pixels(data: bytes) -> Any:
    """The PNG's decoded pixels as an RGBA array, and its size."""
    import numpy as np
    from PIL import Image
    with Image.open(io.BytesIO(data)) as image:
        return np.asarray(image.convert("RGBA"))


def shrink(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/shrunk.png`` and ``out/shrunk.json`` from ``params.image``."""
    _only(params, {"image", "level", "strip", "max_bytes"})
    source = Path(str(params.get("image") or ""))
    if source.suffix.lower() != ".png" or not source.is_file():
        raise Refusal("params.image names a .png file among the call's inputs")
    level = int(params.get("level", 4))
    if not 0 <= level <= 6:
        raise Refusal("params.level is 0 to 6")
    strip = str(params.get("strip", "safe"))
    if strip not in STRIPS:
        raise Refusal(f"params.strip is one of {', '.join(STRIPS)}")
    max_bytes = params.get("max_bytes")
    data = source.read_bytes()
    try:
        before = pixels(data)
    except Exception as error:   # Pillow names what it cannot read
        raise Refusal(f"{source.name} is not a PNG Pillow can read: {error}"[:300]) from None
    try:
        import oxipng
    except ImportError:
        raise Absent("this image lacks pyoxipng") from None
    chunks = {"none": oxipng.StripChunks.none, "safe": oxipng.StripChunks.safe, "all": oxipng.StripChunks.all}[strip]()
    try:
        made = bytes(oxipng.optimize_from_memory(data, level=level, strip=chunks))
    except Exception as error:   # oxipng.PngError
        raise Failure(f"oxipng could not optimise {source.name}: {error}"[:300]) from None
    kept = len(made) >= len(data)
    if kept:
        made = data
    after = pixels(made)
    if before.shape != after.shape or bool((before != after).any()):
        raise Failure(f"the smaller {source.name} decodes to different pixels: refused")
    out = Path("out")
    out.mkdir(exist_ok=True)
    (out / "shrunk.png").write_bytes(made)
    report: dict[str, Any] = {"source": source.name, "level": level, "strip": strip, "bytes_before": len(data),
                              "bytes_after": len(made), "saved_share": round(1 - len(made) / len(data), 4),
                              "source_kept": kept, "size": [int(before.shape[1]), int(before.shape[0])],
                              "pixels_identical": True}
    if max_bytes is not None:
        report["max_bytes"] = int(max_bytes)
        report["under_limit"] = len(made) <= int(max_bytes)
    (out / "shrunk.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    return {"bytes_after": len(made), "saved_share": report["saved_share"],
            **({"under_limit": report["under_limit"]} if "under_limit" in report else {})}
