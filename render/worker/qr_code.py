"""``image.qrcode``: a QR code drawn from text with python-qrcode (lincolnloop, BSD-3-Clause), one code a text, each as a PNG and an SVG under ``out/qr/``.

``tool_run.py`` loads this file beside itself in the graphics interpreter and calls ``make`` with the call's params.
The PNG is read back after it is written: the centre of every module, sampled in the saved file, must give the code's
own matrix, so a colour pair too close to tell apart or a wrong drawing fails the call instead of shipping a code no
phone reads. ``out/qr.json`` gives the version, the error-correction level, the module count, the pixel size and the
read-back. Decoding with a reader is the image bake's check (OpenCV's detector in the tool venv), not this file's.

``Refusal`` is a call that cannot be run as asked; ``Failure`` a drawing that did not read back; ``Absent`` the image's
lack of python-qrcode.
"""
from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

OUT = Path("out")
#: The most bytes a version-40 code holds at level L (8-bit mode); higher levels hold less, and the library says so.
TEXT_MAX = 2953
LEVELS = ("L", "M", "Q", "H")
#: The smallest luminance gap (0 to 255) between the dark and light colour a reader is trusted with.
CONTRAST_MIN = 100


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """The call cannot be run as asked."""


class Failure(Exception):
    """The drawing did not read back as the code."""


def _rgb(value: Any, name: str) -> tuple[int, int, int]:
    if value is None:
        return (0, 0, 0) if name == "dark" else (255, 255, 255)
    if not (isinstance(value, list) and len(value) == 3 and all(isinstance(v, (int, float)) and 0 <= v <= 255 for v in value)):
        raise Refusal(f"{name} is [r, g, b], each 0 to 255")
    return (int(value[0]), int(value[1]), int(value[2]))


def _luma(rgb: tuple[int, int, int]) -> float:
    return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]


def make(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    texts = params.get("texts")
    if not isinstance(texts, list) or not texts or not all(isinstance(s, str) and s for s in texts):
        raise Refusal("texts is a list of 1 to 256 strings, one code each")
    level = str(params.get("error", "M"))
    if level not in LEVELS:
        raise Refusal(f"error is one of {', '.join(LEVELS)}")
    box, border = int(params.get("box", 10)), int(params.get("border", 4))
    dark, light = _rgb(params.get("dark"), "dark"), _rgb(params.get("light"), "light")
    if _luma(light) - _luma(dark) < CONTRAST_MIN:
        raise Refusal(f"dark must be at least {CONTRAST_MIN} levels darker than light (luma {_luma(dark):.0f} against "
                      f"{_luma(light):.0f}): readers need a dark code on a light ground")
    try:
        import qrcode
        import qrcode.image.svg
        from qrcode.exceptions import DataOverflowError
        from PIL import Image
    except ImportError as missing:  # an image made before the pin
        raise Absent(f"python-qrcode is not in this image's graphics interpreter ({missing})") from None
    correction = getattr(qrcode.constants, f"ERROR_CORRECT_{level}")
    version = params.get("version")
    folder = OUT / "qr"
    folder.mkdir(parents=True, exist_ok=True)
    rows = []
    for number, text in enumerate(texts, 1):
        size = len(text.encode("utf-8"))
        if size > TEXT_MAX:
            raise Refusal(f"texts[{number - 1}] is {size} bytes; a QR code holds at most {TEXT_MAX}")
        code = qrcode.QRCode(version=version, error_correction=correction, box_size=box, border=border)
        code.add_data(text)
        try:
            code.make(fit=version is None)
        except DataOverflowError:
            raise Refusal(f"texts[{number - 1}] does not fit a version {version} code at level {level}") from None
        matrix = code.get_matrix()  # with the border, True = dark
        png, svg = folder / f"{number:04d}.png", folder / f"{number:04d}.svg"
        code.make_image(fill_color=dark, back_color=light).get_image().convert("RGB").save(png)
        code.make_image(image_factory=qrcode.image.svg.SvgPathImage).save(str(svg))
        # Read the saved PNG back: each module's centre on the dark side for a dark module, the light for a light.
        read = Image.open(png).convert("L")
        middle = (_luma(dark) + _luma(light)) / 2
        wrong = sum(1 for y, line in enumerate(matrix) for x, cell in enumerate(line)
                    if (read.getpixel((x * box + box // 2, y * box + box // 2)) < middle) != cell)
        if wrong or read.size != (len(matrix) * box, len(matrix) * box):
            raise Failure(f"{png} does not read back as its code: {wrong} modules wrong, size {read.size}")
        rows.append({"png": str(png), "svg": str(svg), "text_bytes": size, "version": code.version,
                     "modules": len(matrix) - 2 * border, "size_px": read.size[0], "modules_wrong": wrong})
    facts = {"error": level, "box": box, "border": border, "contrast": round(_luma(light) - _luma(dark), 1),
             "codes": rows}
    (OUT / "qr.json").write_text(json.dumps(facts, indent=1) + "\n")
    return {"qr": {"codes": len(rows), "error": level, "largest_version": max(r["version"] for r in rows)}}
