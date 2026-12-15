"""``font.bitmap``, ``sprite.tilemap`` and ``sprite.slices``: game-ready 2D assets in numpy and Pillow, no other package.

``tool_run.py`` loads this file beside itself in the graphics interpreter and calls ``bitmap_font``, ``tilemap`` or
``slices`` with the call's params. Each writes under ``out/`` and returns the notes the call answers with. ``Refusal``
is a call that cannot be run as asked; ``Failure`` is an input that gave no result worth using. ``Absent`` is raised
only by ``msdf_font`` (``font.msdf``) in an image without msdfgen; the rest run on the graphics interpreter alone.
A distance-field font (``msdf_font``) is the same BMFont layout with a ``distanceField`` line: each glyph's field comes
from msdfgen (MIT) in em units, aligned to FreeType's box of the glyph, and is drawn back at four times its size and
compared with FreeType's own drawing there before anything is written.

A bitmap font is the AngelCode BMFont text layout (``.fnt``) that Godot, Phaser, PixiJS, libGDX and Unity's TextMesh
importers read, beside one atlas page. Every glyph is drawn by FreeType through Pillow at one pixel size, laid on
shelves, and read back out of the finished page before anything is written. A character the font has no glyph for
draws the font's own missing-glyph box: it is listed as missing and left out, never written as a box.

A tile map is Tiled's JSON map (``.tmj``, format 1.10) with its tileset embedded: the tile pictures laid on one
grid image in the order given, and each layer a list of global tile ids. Orthogonal and isometric (diamond) maps are
drawn to a preview the same way Tiled draws them: a tile taller than its cell stands on the cell's bottom edge.

Sprite-stack slices come from a MagicaVoxel ``.vox`` model: one picture per height, bottom first, on one strip, the
form sprite-stacking renderers (a GameMaker or Godot stack, PICO-8's) read, and a preview that stacks them turned by an
angle. Every voxel of the model is counted back out of the slices.
"""
from __future__ import annotations

import json
import math
import struct
from collections.abc import Mapping
from pathlib import Path
from typing import Any

OUT = Path("out")
#: The printable ASCII characters a font gets when the call names none.
ASCII = "".join(chr(c) for c in range(32, 127))
#: The most characters one bitmap font takes, and the largest page side.
CHARS_MAX = 4096
PAGE_MAX = 4096
#: The most tiles one tileset takes, and the largest map side in cells.
TILES_MAX = 1024
MAP_SIDE_MAX = 512
#: The largest model side, in voxels, the slices take.
VOX_SIDE_MAX = 256


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The input gave no result worth using."""


def _write_json(name: str, doc: Any) -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def shelf_place(sizes: list[tuple[int, int]], side_max: int, gap: int) -> tuple[list[tuple[int, int]], int, int]:
    """Places for ``(w, h)`` boxes on shelves, tallest first, at the narrowest power-of-two width that keeps the
    page no taller than it is wide: the places in the order given, and the page's width and height."""
    order = sorted(range(len(sizes)), key=lambda i: (-sizes[i][1], -sizes[i][0], i))
    width = 64
    while width <= side_max:
        places: list[tuple[int, int]] = [(0, 0)] * len(sizes)
        x = y = shelf = 0
        fits = True
        for i in order:
            w, h = sizes[i][0] + gap, sizes[i][1] + gap
            if w > width:
                fits = False
                break
            if x + w > width:
                x, y, shelf = 0, y + shelf, 0
            places[i] = (x, y)
            x, shelf = x + w, max(shelf, h)
        height = y + shelf
        if fits and height <= width:
            return places, width, 1 << max(0, (height - 1).bit_length())
        width *= 2
    raise Failure(f"the glyphs need a page wider than {side_max} px: use a smaller size or fewer characters")


# -- font.bitmap ---------------------------------------------------------------------------------------------------

def _glyph_mask(font: Any, ch: str) -> tuple[Any, tuple[int, int, int, int]]:
    """``ch``'s coverage as an L picture and its box from the pen origin at the baseline's top (Pillow's ``getbbox``)."""
    from PIL import Image, ImageDraw  # noqa: PLC0415 - the gfx interpreter's

    box = font.getbbox(ch, anchor="ls")
    w, h = max(0, box[2] - box[0]), max(0, box[3] - box[1])
    picture = Image.new("L", (max(1, w), max(1, h)), 0)
    if w and h:
        ImageDraw.Draw(picture).text((-box[0], -box[1]), ch, font=font, fill=255, anchor="ls")
    return picture, box


def bitmap_font(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/font.fnt``, ``out/font.png`` and ``out/font.json`` for ``params.font`` at ``params.size`` px."""
    from PIL import Image, ImageChops, ImageFont  # noqa: PLC0415 - the gfx interpreter's

    size = int(params.get("size") or 32)
    padding = int(params.get("padding", 1))
    chars = "".join(dict.fromkeys("".join(str(part) for part in (params.get("chars") or [ASCII]))))
    if not chars or len(chars) > CHARS_MAX:
        raise Refusal(f"params.chars holds 1 to {CHARS_MAX} characters")
    try:
        font = ImageFont.truetype(str(params["font"]), size)
    except OSError as error:
        raise Failure(f"{params['font']} is not a font FreeType reads: {error}") from None
    ascent, descent = font.getmetrics()
    notdef, _ = _glyph_mask(font, "￿")
    glyphs, missing = [], []
    for ch in chars:
        mask, box = _glyph_mask(font, ch)
        if ch != " " and (mask.getbbox() is None or (mask.size == notdef.size and
                                                     ImageChops.difference(mask, notdef).getbbox() is None)):
            missing.append(ch)
            continue
        glyphs.append({"ch": ch, "mask": mask, "box": box, "advance": round(font.getlength(ch))})
    if not [g for g in glyphs if g["ch"] != " "]:
        raise Failure(f"{params['font']} draws none of the characters asked for")
    places, width, height = shelf_place([g["mask"].size for g in glyphs], int(params.get("max_size") or 2048), padding)
    page = Image.new("L", (width, height), 0)
    for glyph, (x, y) in zip(glyphs, places):
        page.paste(glyph["mask"], (x, y))
    for glyph, (x, y) in zip(glyphs, places):                     # read every glyph back before writing anything
        w, h = glyph["mask"].size
        if ImageChops.difference(page.crop((x, y, x + w, y + h)), glyph["mask"]).getbbox() is not None:
            raise Failure(f"glyph {glyph['ch']!r} did not read back from the page")
    rgba = Image.merge("RGBA", (Image.new("L", page.size, 255),) * 3 + (page,))
    OUT.mkdir(exist_ok=True)
    rgba.save(OUT / "font.png")
    face = font.getname()[0] or Path(str(params["font"])).stem
    lines = [f'info face="{face}" size={size} bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=1 aa=1 '
             f"padding=0,0,0,0 spacing={padding},{padding}",
             f"common lineHeight={ascent + descent} base={ascent} scaleW={width} scaleH={height} pages=1 packed=0",
             'page id=0 file="font.png"', f"chars count={len(glyphs)}"]
    for glyph, (x, y) in zip(glyphs, places):
        w, h = glyph["mask"].size if glyph["mask"].getbbox() else (0, 0)
        lines.append(f"char id={ord(glyph['ch'])} x={x} y={y} width={w} height={h} xoffset={glyph['box'][0]} "
                     f"yoffset={ascent + glyph['box'][1]} xadvance={glyph['advance']} page=0 chnl=15")
    kerning = []
    if params.get("kerning", True) is not False:
        present = [g["ch"] for g in glyphs if g["ch"] != " "][:128]
        for a in present:
            for b in present:
                k = round(font.getlength(a + b) - font.getlength(a) - font.getlength(b))
                if k:
                    kerning.append(f"kerning first={ord(a)} second={ord(b)} amount={k}")
    lines += [f"kernings count={len(kerning)}", *kerning] if kerning else []
    (OUT / "font.fnt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    facts = {"face": face, "size": size, "line_height": ascent + descent, "base": ascent, "page": [width, height],
             "glyphs": len(glyphs), "missing": missing, "kerning_pairs": len(kerning), "read_back": True}
    _write_json("font.json", facts)
    return {"glyphs": len(glyphs), "missing": len(missing), "page": f"{width}x{height}"}


# -- font.msdf (msdfgen, MIT) ------------------------------------------------------------------------------------
#: The distance fields font.msdf writes: msdfgen's multi-channel field, or that with a true distance in alpha.
MSDF_FIELDS = ("msdf", "mtsdf")
#: Each glyph is drawn back from its field at this many times its size and compared with FreeType's own drawing.
MSDF_READ_SCALE = 4
#: A glyph whose field draws back below this overlap with FreeType's drawing fails the call (a broken field).
MSDF_IOU_FLOOR = 0.75


def _msdf_cell(msdfgen: str, field: str, font: str, ch: str, size: int, pxrange: int, box: tuple[int, int, int, int],
               pad: int, work: Path) -> tuple[Any, int, int]:
    """One glyph's field from msdfgen in em units: a ``pad``-pixel margin round Pillow's box of ``ch`` at ``size``,
    so the field's pixels line up with FreeType's. Returns the RGBA cell and its left and top offsets from the pen."""
    import subprocess  # noqa: PLC0415

    from PIL import Image  # noqa: PLC0415 - the gfx interpreter's
    left, top = box[0] - pad, box[1] - pad
    w, h = box[2] - box[0] + 2 * pad, box[3] - box[1] + 2 * pad
    target = work / f"g{ord(ch):x}.png"
    argv = [msdfgen, field, "-font", font, f"0x{ord(ch):X}", "-emnormalize", "-dimensions", str(w), str(h),
            "-pxrange", str(pxrange), "-scale", str(size), "-translate", repr(-left / size), repr((top + h) / size),
            "-o", str(target)]
    done = subprocess.run(argv, capture_output=True, text=True, timeout=60, check=False)
    if done.returncode or not target.is_file():
        raise Failure(f"msdfgen made no field for {ch!r}: {(done.stderr or done.stdout).strip()[-300:]}")
    cell = Image.open(target).convert("RGBA")
    if field == "msdf":
        cell.putalpha(255)
    return cell, left, top


def _msdf_overlap(cell: Any, font_big: Any, ch: str, left: int, top: int) -> float:
    """The field drawn back at MSDF_READ_SCALE (each channel bilinear, then the median of three, cut at one half)
    against FreeType's coverage of ``ch`` at that size, as intersection over union."""
    import numpy as np  # noqa: PLC0415
    from PIL import Image, ImageDraw  # noqa: PLC0415
    k = MSDF_READ_SCALE
    size = (cell.width * k, cell.height * k)
    channels = [np.asarray(c.resize(size, Image.BILINEAR), dtype=np.float32) for c in cell.split()[:3]]
    inside = np.median(np.stack(channels), axis=0) > 127.5
    truth = Image.new("L", size, 0)
    ImageDraw.Draw(truth).text((-left * k, -top * k), ch, font=font_big, fill=255, anchor="ls")
    drawn = np.asarray(truth) > 127
    union = np.logical_or(inside, drawn).sum()
    return 1.0 if union == 0 else float(np.logical_and(inside, drawn).sum() / union)


def msdf_font(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/font.fnt``, ``out/font.png`` and ``out/font.json``: a multi-channel signed distance field font."""
    import tempfile  # noqa: PLC0415

    from PIL import Image, ImageChops, ImageFont  # noqa: PLC0415 - the gfx interpreter's
    msdfgen = tools.get("msdfgen")
    if not msdfgen:
        raise Absent("this image carries no msdfgen")
    field = str(params.get("field") or "msdf")
    if field not in MSDF_FIELDS:
        raise Refusal(f"params.field is one of {', '.join(MSDF_FIELDS)}")
    size, pxrange = int(params.get("size") or 32), int(params.get("pxrange") or 4)
    chars = "".join(dict.fromkeys("".join(str(part) for part in (params.get("chars") or [ASCII]))))
    if not chars or len(chars) > CHARS_MAX:
        raise Refusal(f"params.chars holds 1 to {CHARS_MAX} characters")
    path = str(params["font"])
    try:
        font, font_big = ImageFont.truetype(path, size), ImageFont.truetype(path, size * MSDF_READ_SCALE)
    except OSError as error:
        raise Failure(f"{path} is not a font FreeType reads: {error}") from None
    ascent, descent = font.getmetrics()
    notdef, _ = _glyph_mask(font, "\uffff")
    pad = pxrange // 2 + 1
    glyphs, missing = [], []
    with tempfile.TemporaryDirectory() as tmp:
        for ch in chars:
            mask, box = _glyph_mask(font, ch)
            drawn = mask.getbbox() is not None
            if ch != " " and (not drawn or (mask.size == notdef.size and
                                             ImageChops.difference(mask, notdef).getbbox() is None)):
                missing.append(ch)
                continue
            glyph = {"ch": ch, "advance": round(font.getlength(ch)), "cell": None, "left": 0, "top": 0, "iou": None}
            if drawn:
                glyph["cell"], glyph["left"], glyph["top"] = _msdf_cell(msdfgen, field, path, ch, size, pxrange, box,
                                                                        pad, Path(tmp))
                glyph["iou"] = round(_msdf_overlap(glyph["cell"], font_big, ch, glyph["left"], glyph["top"]), 4)
            glyphs.append(glyph)
    shaped = [g for g in glyphs if g["cell"] is not None]
    if not shaped:
        raise Failure(f"{path} draws none of the characters asked for")
    worst = min(shaped, key=lambda g: g["iou"])
    if worst["iou"] < MSDF_IOU_FLOOR:
        raise Failure(f"glyph {worst['ch']!r} draws back from its field at overlap {worst['iou']} with FreeType's "
                      f"drawing (floor {MSDF_IOU_FLOOR}): the field is broken")
    sizes = [g["cell"].size if g["cell"] is not None else (1, 1) for g in glyphs]
    places, width, height = shelf_place(sizes, int(params.get("max_size") or 2048), 1)
    page = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    for glyph, (x, y) in zip(glyphs, places):
        if glyph["cell"] is not None:
            page.paste(glyph["cell"], (x, y))
    for glyph, (x, y) in zip(glyphs, places):                     # read every field back before writing anything
        cell = glyph["cell"]
        if cell is not None and ImageChops.difference(page.crop((x, y, x + cell.width, y + cell.height)),
                                                      cell).getbbox() is not None:
            raise Failure(f"glyph {glyph['ch']!r} did not read back from the page")
    OUT.mkdir(exist_ok=True)
    page.save(OUT / "font.png")
    face = font.getname()[0] or Path(path).stem
    lines = [f'info face="{face}" size={size} bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=1 aa=1 '
             f"padding=0,0,0,0 spacing=1,1",
             f"common lineHeight={ascent + descent} base={ascent} scaleW={width} scaleH={height} pages=1 packed=0",
             'page id=0 file="font.png"', f"chars count={len(glyphs)}"]
    for glyph, (x, y) in zip(glyphs, places):
        w, h = glyph["cell"].size if glyph["cell"] is not None else (0, 0)
        lines.append(f"char id={ord(glyph['ch'])} x={x} y={y} width={w} height={h} xoffset={glyph['left']} "
                     f"yoffset={ascent + glyph['top']} xadvance={glyph['advance']} page=0 chnl=15")
    lines.append(f"distanceField fieldType={field} distanceRange={pxrange}")
    (OUT / "font.fnt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    overlaps = [g["iou"] for g in shaped]
    facts = {"face": face, "field": field, "size": size, "distance_range": pxrange, "line_height": ascent + descent,
             "base": ascent, "page": [width, height], "glyphs": len(glyphs), "missing": missing, "read_back": True,
             "draw_back": {"scale": MSDF_READ_SCALE, "min_iou": min(overlaps),
                           "mean_iou": round(sum(overlaps) / len(overlaps), 4), "worst": worst["ch"],
                           "by_char": {g["ch"]: g["iou"] for g in shaped}}}
    _write_json("font.json", facts)
    return {"glyphs": len(glyphs), "missing": len(missing), "page": f"{width}x{height}", "min_iou": min(overlaps)}


# -- sprite.tilemap ------------------------------------------------------------------------------------------------

def _read_map(path: str) -> dict[str, Any]:
    try:
        doc = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise Failure(f"{path} is not a JSON map: {error}") from None
    if not isinstance(doc, dict) or not isinstance(doc.get("legend"), dict) or not isinstance(doc.get("layers"), list):
        raise Refusal("the map is {legend: {character: tile picture}, layers: [{name, rows: [text, ...]}], "
                      "orientation?: orthogonal or isometric, cell?: [w, h]}")
    return doc


def tilemap(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/map.tmj``, ``out/tileset.png``, ``out/preview.png`` and ``out/tilemap.json`` from ``params.map``."""
    from PIL import Image  # noqa: PLC0415 - the gfx interpreter's

    doc = _read_map(str(params["map"]))
    tiles = [str(t) for t in params["tiles"]]
    orientation = str(params.get("orientation") or doc.get("orientation") or "orthogonal")
    if orientation not in ("orthogonal", "isometric"):
        raise Refusal("orientation is orthogonal or isometric")
    pictures = []
    for name in tiles:
        try:
            with Image.open(name) as picture:
                pictures.append(picture.convert("RGBA"))
        except (OSError, ValueError) as error:
            raise Failure(f"{name} is not a picture this image reads: {error}") from None
    sizes = {p.size for p in pictures}
    if len(sizes) != 1:
        raise Failure(f"every tile is one size; these are {sorted(sizes)}")
    tw, th = sizes.pop()
    cell = doc.get("cell") or [tw, th // 2 if orientation == "isometric" else th]
    cw, ch = int(cell[0]), int(cell[1])
    legend = {str(k): str(v) for k, v in doc["legend"].items()}
    unknown = sorted({v for v in legend.values()} - set(tiles))
    if unknown:
        raise Refusal(f"the legend names {unknown[0]}, which is not one of params.tiles")
    gid = {name: i + 1 for i, name in enumerate(tiles)}
    layers, rows_n, cols_n = [], 0, 0
    for layer in doc["layers"]:
        rows = [str(r) for r in layer.get("rows") or []]
        rows_n, cols_n = max(rows_n, len(rows)), max([cols_n, *map(len, rows)])
        layers.append((str(layer.get("name") or f"layer{len(layers) + 1}"), rows))
    if not layers or not rows_n or rows_n > MAP_SIDE_MAX or cols_n > MAP_SIDE_MAX:
        raise Refusal(f"the map has 1 or more layers of 1 to {MAP_SIDE_MAX} rows and columns")
    out_layers, used = [], set()
    for i, (name, rows) in enumerate(layers):
        data = []
        for y in range(rows_n):
            row = rows[y] if y < len(rows) else ""
            for x in range(cols_n):
                c = row[x] if x < len(row) else "."
                if c in (".", " "):
                    data.append(0)
                elif c not in legend:
                    raise Refusal(f"layer {name} row {y + 1} column {x + 1} is {c!r}, which the legend lacks")
                else:
                    data.append(gid[legend[c]])
                    used.add(legend[c])
        out_layers.append({"id": i + 1, "name": name, "type": "tilelayer", "width": cols_n, "height": rows_n,
                           "x": 0, "y": 0, "opacity": 1, "visible": True, "data": data})
    columns = max(1, min(len(tiles), int(math.ceil(math.sqrt(len(tiles))))))
    sheet = Image.new("RGBA", (columns * tw, int(math.ceil(len(tiles) / columns)) * th), (0, 0, 0, 0))
    for i, picture in enumerate(pictures):
        sheet.paste(picture, ((i % columns) * tw, (i // columns) * th))
    OUT.mkdir(exist_ok=True)
    sheet.save(OUT / "tileset.png")
    tmj = {"type": "map", "version": "1.10", "tiledversion": "1.10.2", "orientation": orientation,
           "renderorder": "right-down", "width": cols_n, "height": rows_n, "tilewidth": cw, "tileheight": ch,
           "infinite": False, "nextlayerid": len(out_layers) + 1, "nextobjectid": 1, "layers": out_layers,
           "tilesets": [{"firstgid": 1, "name": "tiles", "image": "tileset.png", "imagewidth": sheet.width,
                         "imageheight": sheet.height, "tilewidth": tw, "tileheight": th, "tilecount": len(tiles),
                         "columns": columns, "margin": 0, "spacing": 0,
                         "tiles": [{"id": i, "properties": [{"name": "source", "type": "string", "value": n}]}
                                   for i, n in enumerate(tiles)]}]}
    if orientation == "isometric":
        width, height = (cols_n + rows_n) * cw // 2, (cols_n + rows_n) * ch // 2 + (th - ch)
    else:
        width, height = cols_n * cw, rows_n * ch + (th - ch)
    preview = Image.new("RGBA", (max(1, width), max(1, height)), (0, 0, 0, 0))
    for layer in out_layers:
        for index, g in enumerate(layer["data"]):
            if not g:
                continue
            x, y = index % cols_n, index // cols_n
            if orientation == "isometric":
                left, bottom = (x - y) * cw // 2 + (rows_n - 1) * cw // 2, (x + y + 1) * ch // 2 + (th - ch)
            else:
                left, bottom = x * cw, (y + 1) * ch + (th - ch)
            preview.alpha_composite(pictures[g - 1], (left + (cw - tw) // 2, bottom - th))
    preview.save(OUT / "preview.png")
    (OUT / "map.tmj").write_text(json.dumps(tmj, indent=1) + "\n", encoding="utf-8")
    placed = sum(1 for layer in out_layers for g in layer["data"] if g)
    _write_json("tilemap.json", {"orientation": orientation, "cells": [cols_n, rows_n], "cell_px": [cw, ch],
                                 "tile_px": [tw, th], "layers": len(out_layers), "placed": placed,
                                 "unused_tiles": [t for t in tiles if t not in used], "preview": [width, height]})
    return {"placed": placed, "layers": len(out_layers), "orientation": orientation}


# -- sprite.slices -------------------------------------------------------------------------------------------------

def read_vox(data: bytes) -> tuple[tuple[int, int, int], list[tuple[int, int, int, int]], list[tuple[int, ...]]]:
    """A MagicaVoxel file's first model: its size, its voxels ``(x, y, z, colour index)`` and its 256-colour palette."""
    if data[:4] != b"VOX " or len(data) < 20:
        raise Failure("not a MagicaVoxel .vox file (it starts with 'VOX ')")
    size, voxels, palette, at = None, None, None, 8
    while at + 12 <= len(data):
        cid, content, children = data[at:at + 4], *struct.unpack_from("<ii", data, at + 4)
        body = data[at + 12:at + 12 + content]
        if cid == b"MAIN":
            at += 12 + content
            continue
        if cid == b"SIZE" and size is None:
            size = struct.unpack_from("<iii", body)
        elif cid == b"XYZI" and voxels is None:
            n = struct.unpack_from("<i", body)[0]
            voxels = [tuple(body[4 + 4 * i:8 + 4 * i]) for i in range(n)]
        elif cid == b"RGBA":
            palette = [tuple(body[4 * i:4 * i + 4]) for i in range(256)]
        at += 12 + content + children
    if size is None or voxels is None:
        raise Failure("the .vox file holds no SIZE and XYZI model")
    if palette is None:
        raise Failure("the .vox file carries no RGBA palette chunk: save it again from MagicaVoxel")
    return size, voxels, palette


def slices(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/slices.png``, ``out/preview.png`` and ``out/slices.json`` from ``params.model``."""
    from PIL import Image  # noqa: PLC0415 - the gfx interpreter's

    try:
        size, voxels, palette = read_vox(Path(str(params["model"])).read_bytes())
    except (OSError, struct.error) as error:
        raise Failure(f"{params['model']} could not be read as .vox: {error}") from None
    sx, sy, sz = size
    if max(size) > VOX_SIDE_MAX or min(size) < 1:
        raise Failure(f"the model is {sx}x{sy}x{sz}; each side is 1 to {VOX_SIDE_MAX} voxels")
    scale = int(params.get("scale") or 1)
    layers = [Image.new("RGBA", (sx, sy), (0, 0, 0, 0)) for _ in range(sz)]
    for x, y, z, i in voxels:
        if x < sx and y < sy and z < sz and i:
            layers[z].putpixel((x, sy - 1 - y), palette[i - 1])   # MagicaVoxel's y grows away; a picture's grows down
    counted = sum(sum(layer.getchannel("A").point(lambda a: 1 if a else 0).histogram()[1:2]) for layer in layers)
    expected = len({(x, y, z) for x, y, z, i in voxels if i and x < sx and y < sy and z < sz})
    if counted != expected:
        raise Failure(f"{counted} voxels read back from the slices, not {expected}")
    big = [layer.resize((sx * scale, sy * scale), Image.NEAREST) for layer in layers]
    strip = Image.new("RGBA", (sx * scale * sz, sy * scale), (0, 0, 0, 0))
    for z, layer in enumerate(big):
        strip.paste(layer, (z * sx * scale, 0))
    angle, spacing = float(params.get("angle", 30)), int(params.get("spacing") or scale)
    turned = [layer.rotate(angle, resample=Image.NEAREST, expand=True) for layer in big]
    pw, ph = max(t.width for t in turned), max(t.height for t in turned) + spacing * (sz - 1)
    preview = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    for z, layer in enumerate(turned):
        preview.alpha_composite(layer, ((pw - layer.width) // 2, ph - layer.height - z * spacing))
    OUT.mkdir(exist_ok=True)
    strip.save(OUT / "slices.png")
    preview.save(OUT / "preview.png")
    _write_json("slices.json", {"model": [sx, sy, sz], "slices": sz, "slice_px": [sx * scale, sy * scale],
                                "order": "bottom_to_top", "voxels": counted, "scale": scale, "angle": angle,
                                "spacing": spacing})
    return {"slices": sz, "voxels": counted}
