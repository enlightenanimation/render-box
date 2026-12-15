"""``image.print_sheet``: card faces (and an optional back) imposed on press sheets with bleed and crop marks.

A deck goes to a print shop, or to a person printing at home, as whole sheets: as many cards as fit, each with its
bleed kept, and thin marks outside the cards that show where the cutter goes. This file does that imposition with
Pillow alone, no trained weights and no layout program.

**Card size.** ``card_mm`` is the trim size ``[width, height]`` in millimetres (``[63, 88]`` poker, ``[70, 120]`` tarot) and
``bleed_mm`` (default 3) the art beyond the trim on each side. A picture whose shape is the trim plus bleed is placed
as it is; a picture whose shape is the trim alone gets its bleed by mirroring its outer strip (``bleed: mirrored`` in
the report, a printer's usual stand-in when the art stops at the trim); any other shape is refused, saying which two
shapes it would take. Every picture is resampled to the size at ``dpi`` (default 300).

**Sheet.** ``sheet`` is ``a4`` (default), ``letter``, ``a3``, ``sra3`` or ``tabloid``, or ``sheet_mm`` names any
``[width, height]``. The grid is as many cards as fit, in the orientation (portrait or landscape sheet) that holds more, with
``gutter_mm`` between cards (default twice the bleed, so each card keeps its whole bleed; 0 butts the cards so
neighbours share each cut and only the grid's outer edge keeps its bleed, which fits nine poker cards on A4) and room outside the grid
for the marks; the grid is centred. A card larger than the sheet is refused.

**Crop marks.** On each trim line of the grid, outside the grid, a mark starts ``mark_offset_mm`` (default 3) from the
grid's outer trim edge and runs ``mark_length_mm`` (default 5) outward, ``mark_weight_pt`` (default 0.25 pt) wide, in
black (all four inks on a CMYK page, the usual registration colour). The offset must be at least the bleed, so no mark
prints on art. ``out/sheets.json`` gives every mark as a segment in millimetres from the sheet's top left, and every
card's trim box, so a check can measure the page against it.

**Backs.** ``back`` names one card-back picture: after each face sheet comes a back sheet, its columns mirrored, so a
sheet printed on both sides and flipped on its long edge lines each back up with its face.

**Outputs.** ``out/sheets.pdf`` (every page, at ``dpi``), ``out/pages/sheet-01.png`` ... one PNG a page (``image.print_export``
takes one of these to a CMYK TIFF), ``out/sheets.json``. Pages are RGB, or CMYK when every input is CMYK. Up to
``MAX_PAGES`` pages a call and ``MAX_CARDS`` faces.

``tool_run.py`` loads this file beside itself in the graphics interpreter (Pillow).
"""
from __future__ import annotations

import json
import math
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any

OUT = Path("out")
MM_PER_INCH = 25.4
POINTS_PER_INCH = 72.0
MAX_CARDS = 144
MAX_PAGES = 16
SHEETS = {"a4": (210.0, 297.0), "letter": (215.9, 279.4), "a3": (297.0, 420.0), "sra3": (320.0, 450.0),
          "tabloid": (279.4, 431.8)}
SHAPE_TOLERANCE = 0.01
KNOWN = frozenset({"images", "back", "card_mm", "bleed_mm", "sheet", "sheet_mm", "gutter_mm", "dpi", "mark_offset_mm",
                   "mark_length_mm", "mark_weight_pt"})
SIZE = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*[x×]\s*(\d+(?:\.\d+)?)\s*$")


class Absent(Exception):
    """The image lacks Pillow."""


class Refusal(Exception):
    """The call cannot be laid out as asked."""


class Failure(Exception):
    """An input gave nothing to lay out."""


def size_mm(value: Any, key: str) -> tuple[float, float]:
    if isinstance(value, (list, tuple)) and len(value) == 2:
        try:
            w, h = float(value[0]), float(value[1])
        except (TypeError, ValueError):
            raise Refusal(f"params.{key} is [width, height] in millimetres, such as [63, 88]") from None
    else:
        found = SIZE.match(str(value))
        if not found:
            raise Refusal(f"params.{key} is [width, height] in millimetres, such as [63, 88]")
        w, h = float(found.group(1)), float(found.group(2))
    if not (5 <= w <= 1000 and 5 <= h <= 1000):
        raise Refusal(f"params.{key} is 5 to 1000 mm a side")
    return w, h


def number(params: Mapping[str, Any], key: str, default: float, low: float, high: float) -> float:
    value = params.get(key, default)
    try:
        value = float(value)
    except (TypeError, ValueError):
        raise Refusal(f"params.{key} is a number from {low:g} to {high:g}") from None
    if not low <= value <= high:
        raise Refusal(f"params.{key} is a number from {low:g} to {high:g}")
    return value


def fit_grid(sheet: tuple[float, float], card: tuple[float, float], gutter: float, margin: float) -> tuple[int, int]:
    """Columns and rows of trim boxes ``card`` that fit on ``sheet`` with ``gutter`` between and ``margin`` around."""
    def count(span: float, side: float) -> int:
        room = span - 2 * margin
        return max(0, int(math.floor((room + gutter) / (side + gutter) + 1e-9)))
    return count(sheet[0], card[0]), count(sheet[1], card[1])


def with_bleed(picture: Any, card_px: tuple[int, int], bleed_px: int, Image: Any) -> tuple[Any, str]:
    """The picture at trim plus bleed: as given when its shape is that, else its trim with a mirrored bleed."""
    full = (card_px[0] + 2 * bleed_px, card_px[1] + 2 * bleed_px)
    shape = picture.width / picture.height
    if abs(shape / (full[0] / full[1]) - 1) <= SHAPE_TOLERANCE:
        return picture.resize(full, Image.LANCZOS), "given"
    if abs(shape / (card_px[0] / card_px[1]) - 1) <= SHAPE_TOLERANCE:
        trim = picture.resize(card_px, Image.LANCZOS)
        if bleed_px == 0:
            return trim, "none"
        canvas = Image.new(trim.mode, full)
        canvas.paste(trim, (bleed_px, bleed_px))
        b, (w, h) = bleed_px, card_px
        flip_lr, flip_tb = Image.FLIP_LEFT_RIGHT, Image.FLIP_TOP_BOTTOM
        canvas.paste(trim.crop((0, 0, b, h)).transpose(flip_lr), (0, b))
        canvas.paste(trim.crop((w - b, 0, w, h)).transpose(flip_lr), (b + w, b))
        top = canvas.crop((0, b, full[0], 2 * b)).transpose(flip_tb)
        bottom = canvas.crop((0, h, full[0], h + b)).transpose(flip_tb)
        canvas.paste(top, (0, 0))
        canvas.paste(bottom, (0, h + b))
        return canvas, "mirrored"
    raise Failure(f"a picture of {picture.width}x{picture.height} is neither the trim plus bleed's shape "
                  f"({full[0]}x{full[1]} at this dpi) nor the trim's ({card_px[0]}x{card_px[1]})")


def impose(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/sheets.pdf``, ``out/sheet-NN.png`` and ``out/sheets.json``."""
    try:
        from PIL import Image, ImageDraw  # noqa: PLC0415
    except ImportError:
        raise Absent("this image lacks Pillow") from None
    unknown = sorted(set(params) - KNOWN)
    if unknown:
        raise Refusal(f"params.{unknown[0]} is not a setting of image.print_sheet")
    names = [str(n) for n in (params.get("images") or [])]
    if not 1 <= len(names) <= MAX_CARDS:
        raise Refusal(f"params.images names 1 to {MAX_CARDS} card faces")
    card = size_mm(params.get("card_mm") or (63, 88), "card_mm")
    bleed = number(params, "bleed_mm", 3.0, 0.0, 10.0)
    gutter = number(params, "gutter_mm", 2 * bleed, 0.0, 30.0)
    if 0 < gutter < 2 * bleed:
        raise Refusal(f"params.gutter_mm is 0 (cards butted, neighbours share each cut) or at least twice the bleed "
                      f"({2 * bleed:g} mm), so neighbours' bleeds do not overlap")
    offset = number(params, "mark_offset_mm", max(3.0, bleed), 0.0, 20.0)
    if offset < bleed:
        raise Refusal(f"params.mark_offset_mm is at least the bleed ({bleed:g} mm): a nearer mark prints on art")
    length = number(params, "mark_length_mm", 5.0, 1.0, 20.0)
    weight_pt = number(params, "mark_weight_pt", 0.25, 0.1, 2.0)
    dpi = int(number(params, "dpi", 300, 72, 1200))
    if params.get("sheet_mm"):
        sheet, sheet_name = size_mm(params["sheet_mm"], "sheet_mm"), "custom"
    else:
        sheet_name = str(params.get("sheet") or "a4")
        if sheet_name not in SHEETS:
            raise Refusal(f"params.sheet is one of {', '.join(SHEETS)}, or name params.sheet_mm")
        sheet = SHEETS[sheet_name]
    margin = offset + length + 1.0
    portrait = fit_grid(sheet, card, gutter, margin)
    landscape = fit_grid((sheet[1], sheet[0]), card, gutter, margin)
    if landscape[0] * landscape[1] > portrait[0] * portrait[1]:
        sheet, (cols, rows), orientation = (sheet[1], sheet[0]), landscape, "landscape"
    else:
        (cols, rows), orientation = portrait, "portrait"
    per_sheet = cols * rows
    if per_sheet == 0:
        raise Refusal(f"a {card[0]:g}x{card[1]:g} mm card with its marks does not fit a {sheet[0]:g}x{sheet[1]:g} mm "
                      "sheet: name a larger params.sheet or params.sheet_mm")
    faces = math.ceil(len(names) / per_sheet)
    pages = faces * (2 if params.get("back") else 1)
    if pages > MAX_PAGES:
        raise Refusal(f"{len(names)} cards at {per_sheet} a sheet make {pages} pages: this op writes up to "
                      f"{MAX_PAGES} a call; split the deck")

    px = dpi / MM_PER_INCH
    card_px = (round(card[0] * px), round(card[1] * px))
    bleed_px = round(bleed * px)
    sheet_px = (round(sheet[0] * px), round(sheet[1] * px))
    grid_w = cols * card[0] + (cols - 1) * gutter
    grid_h = rows * card[1] + (rows - 1) * gutter
    left, top = (sheet[0] - grid_w) / 2, (sheet[1] - grid_h) / 2

    def opened(name: str) -> Any:
        try:
            with Image.open(name) as raw:
                raw.load()
                return raw.copy()
        except (OSError, ValueError):
            raise Failure(f"{name} is not a picture this image reads") from None

    pictures = [opened(n) for n in names]
    back = opened(str(params["back"])) if params.get("back") else None
    cmyk = all(p.mode == "CMYK" for p in pictures + ([back] if back else []))
    mode, paper, ink = ("CMYK", (0, 0, 0, 0), (255, 255, 255, 255)) if cmyk else ("RGB", (255, 255, 255), (0, 0, 0))
    bleeds: set[str] = set()

    def ready(picture: Any) -> Any:
        placed, how = with_bleed(picture.convert(mode), card_px, bleed_px, Image)
        bleeds.add(how)
        return placed

    faces_ready = [ready(p) for p in pictures]
    back_ready = ready(back) if back is not None else None

    trims = [(left + c * (card[0] + gutter), top + r * (card[1] + gutter)) for r in range(rows) for c in range(cols)]
    xs = sorted({round(x, 4) for x, _ in trims} | {round(x + card[0], 4) for x, _ in trims})
    ys = sorted({round(y, 4) for _, y in trims} | {round(y + card[1], 4) for _, y in trims})
    marks = []
    for x in xs:
        marks.append({"x1": x, "y1": top - offset, "x2": x, "y2": top - offset - length, "side": "top"})
        marks.append({"x1": x, "y1": top + grid_h + offset, "x2": x, "y2": top + grid_h + offset + length,
                      "side": "bottom"})
    for y in ys:
        marks.append({"x1": left - offset, "y1": y, "x2": left - offset - length, "y2": y, "side": "left"})
        marks.append({"x1": left + grid_w + offset, "y1": y, "x2": left + grid_w + offset + length, "y2": y,
                      "side": "right"})
    weight_px = max(1, round(weight_pt / POINTS_PER_INCH * dpi))

    def page(cards: list[Any], mirrored: bool) -> Any:
        sheet_im = Image.new(mode, sheet_px, paper)
        for index, picture in enumerate(cards):
            r, c = divmod(index, cols)
            if mirrored:
                c = cols - 1 - c
            x, y = trims[r * cols + c]
            sheet_im.paste(picture, (round(x * px) - bleed_px, round(y * px) - bleed_px))
        draw = ImageDraw.Draw(sheet_im)
        for m in marks:
            a, b = (m["x1"] * px, m["y1"] * px), (m["x2"] * px, m["y2"] * px)
            if a[0] == b[0]:
                x0 = round(a[0]) - weight_px // 2
                draw.rectangle((x0, round(min(a[1], b[1])), x0 + weight_px - 1, round(max(a[1], b[1]))), fill=ink)
            else:
                y0 = round(a[1]) - weight_px // 2
                draw.rectangle((round(min(a[0], b[0])), y0, round(max(a[0], b[0])), y0 + weight_px - 1), fill=ink)
        return sheet_im

    images, layout = [], []
    for n in range(faces):
        chunk = faces_ready[n * per_sheet:(n + 1) * per_sheet]
        images.append(page(chunk, False))
        layout.append({"page": len(images), "side": "face", "cards": names[n * per_sheet:(n + 1) * per_sheet]})
        if back_ready is not None:
            images.append(page([back_ready] * len(chunk), True))
            layout.append({"page": len(images), "side": "back", "cards": [str(params["back"])] * len(chunk),
                           "mirrored_columns": True})
    (OUT / "pages").mkdir(parents=True, exist_ok=True)
    files = []
    for number_, im in enumerate(images, 1):
        target = OUT / "pages" / f"sheet-{number_:02d}.png"
        im.save(target, dpi=(dpi, dpi)) if mode == "RGB" else im.save(target.with_suffix(".tif"), dpi=(dpi, dpi))
        files.append((target if mode == "RGB" else target.with_suffix(".tif")).as_posix())
    images[0].save(OUT / "sheets.pdf", save_all=True, append_images=images[1:], resolution=float(dpi))
    report = {"schema": "render.print_sheet.v1", "op": "image.print_sheet", "pdf": "out/sheets.pdf", "pages": files,
              "mode": mode, "dpi": dpi, "sheet": sheet_name, "sheet_mm": [round(sheet[0], 2), round(sheet[1], 2)],
              "orientation": orientation, "sheet_px": list(sheet_px), "card_mm": list(card), "bleed_mm": bleed,
              "card_px": list(card_px), "bleed_px": bleed_px, "bleed": sorted(bleeds), "gutter_mm": gutter,
              "columns": cols, "rows": rows, "cards_per_sheet": per_sheet, "face_sheets": faces,
              "back": str(params["back"]) if params.get("back") else None,
              "trim_boxes_mm": [[round(x, 3), round(y, 3), round(x + card[0], 3), round(y + card[1], 3)]
                                for x, y in trims],
              "marks": {"offset_mm": offset, "length_mm": length, "weight_pt": weight_pt, "weight_px": weight_px,
                        "colour": "registration (all inks)" if cmyk else "black",
                        "segments_mm": [{k: (round(v, 3) if isinstance(v, float) else v) for k, v in m.items()}
                                        for m in marks]},
              "layout": layout}
    (OUT / "sheets.json").write_text(json.dumps(report, indent=1) + "\n")
    return report
