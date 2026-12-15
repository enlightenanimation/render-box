"""``puppet.from_layers``: a layered drawing (OpenRaster, ``.ora``) turned into the rig ``puppet.render`` draws.

An ``.ora`` file is a zip with ``stack.xml`` (the canvas size and each layer's name, place and picture) and one PNG a
layer; Krita, GIMP and MyPaint write it. Each visible layer becomes one part, trimmed to its opaque pixels, and the
layer's name says how the parts hang together:

- ``arm`` is a part called ``arm``; ``arm@body`` makes it a child of ``body`` (it turns with it).
- ``arm.pivot`` is not drawn: the middle of whatever is painted on it is where ``arm`` turns. Hide it in the editor.

A part with no pivot layer turns about the middle of where its box overlaps its parent's (a joint is where two parts
overlap), or about its own middle when it has no parent or does not touch it. Parts draw in the drawing's own order.

``out/rig.json`` is ``render.puppet_rig.v1`` at the canvas size, naming ``parts/<id>.png``; the pictures are written
to ``out/parts/``. The parts are then put back together from the rig's own numbers and compared with the flattened
drawing: ``rest_matches_drawing`` says the rig at rest is the drawing, pixel for pixel. Layer opacity is baked into
the part; blend modes other than normal are not kept, and are named in the report.

``tool_run.py`` loads this file beside itself in the graphics interpreter (numpy and Pillow).
"""
from __future__ import annotations

import io
import json
import re
import zipfile
from collections.abc import Mapping
from pathlib import Path
from typing import Any
from xml.etree import ElementTree

OUT = Path("out")
RIG_SCHEMA = "render.puppet_rig.v1"
MOST_PARTS, MOST_SIDE, MOST_BYTES = 64, 3840, 64_000_000
KNOWN = {"drawing", "fps"}
NAME = re.compile(r"[A-Za-z0-9_-]{1,48}")


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """The call cannot be run as asked."""


class Failure(Exception):
    """The inputs gave no result worth using."""


def read_layers(path: str) -> tuple[int, int, list[dict[str, Any]]]:
    """The canvas size and every layer of an ``.ora``, top first: its name, canvas-sized RGBA picture and flags."""
    from PIL import Image  # noqa: PLC0415

    try:
        with zipfile.ZipFile(path) as archive:
            sizes = {info.filename: info.file_size for info in archive.infolist()}
            if "stack.xml" not in sizes or sizes["stack.xml"] > 2_000_000:
                raise Failure(f"{path} holds no stack.xml: it is not an OpenRaster drawing")
            root = ElementTree.fromstring(archive.read("stack.xml"))  # noqa: S314 - no entities are expanded by ElementTree
            width, height = int(root.get("w") or 0), int(root.get("h") or 0)
            if not (1 <= width <= MOST_SIDE and 1 <= height <= MOST_SIDE):
                raise Failure(f"the drawing's canvas is {width}x{height}: this op takes 1 to {MOST_SIDE} px a side")
            layers = []
            for node in root.iter("layer"):
                src = node.get("src") or ""
                if len(layers) >= 2 * MOST_PARTS or sizes.get(src, MOST_BYTES + 1) > MOST_BYTES:
                    raise Failure(f"the drawing has more than {2 * MOST_PARTS} layers, or layer {src or '?'} is missing or too large")
                with Image.open(io.BytesIO(archive.read(src))) as opened:
                    picture = opened.convert("RGBA")
                if picture.width > MOST_SIDE or picture.height > MOST_SIDE:
                    raise Failure(f"layer {src} is larger than {MOST_SIDE} px a side")
                opacity = max(0.0, min(1.0, float(node.get("opacity") or 1.0)))
                if opacity < 1.0:
                    picture.putalpha(picture.getchannel("A").point(lambda a, o=opacity: int(a * o + 0.5)))
                full = Image.new("RGBA", (width, height), (0, 0, 0, 0))
                full.paste(picture, (int(float(node.get("x") or 0)), int(float(node.get("y") or 0))))
                layers.append({"name": (node.get("name") or "").strip(), "picture": full,
                               "hidden": (node.get("visibility") or "visible") == "hidden",
                               "blend": node.get("composite-op") or "svg:src-over"})
    except (zipfile.BadZipFile, OSError, ValueError, KeyError, ElementTree.ParseError) as error:
        raise Failure(f"{path} is not an OpenRaster drawing this image reads: {error}") from None
    return width, height, layers


def build(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/rig.json``, ``out/parts/<id>.png`` and ``out/layers.json``."""
    try:
        import numpy as np  # noqa: PLC0415
        from PIL import Image  # noqa: PLC0415
    except ImportError:
        raise Absent("this image lacks numpy or Pillow") from None
    unknown = sorted(set(params) - KNOWN)
    if unknown:
        raise Refusal(f"params.{unknown[0]} is not a setting of puppet.from_layers")
    fps, background = int(params.get("fps") or 24), "#ffffff"
    if not 1 <= fps <= 60:
        raise Refusal("params.fps is 1 to 60")
    width, height, layers = read_layers(str(params.get("drawing") or ""))
    pivots: dict[str, tuple[float, float]] = {}
    drawn: list[dict[str, Any]] = []
    blends = []
    for layer in layers:
        name = layer["name"]
        box = layer["picture"].getchannel("A").getbbox()
        if name.endswith(".pivot"):
            if box:
                alpha = np.asarray(layer["picture"].getchannel("A"), np.float64)
                ys, xs = np.nonzero(alpha)
                weight = alpha[ys, xs]
                pivots[name[:-6]] = (float((xs * weight).sum() / weight.sum()) + 0.5, float((ys * weight).sum() / weight.sum()) + 0.5)
            continue
        if layer["hidden"] or not box:
            continue
        part, _, parent = name.partition("@")
        if not NAME.fullmatch(part) or (parent and not NAME.fullmatch(parent)):
            raise Failure(f"layer name {name!r}: a part is letters, digits, _ or -, as id or id@parent")
        if layer["blend"] != "svg:src-over":
            blends.append(part)
        drawn.append({"id": part, "parent": parent or None, "box": box, "picture": layer["picture"].crop(box)})
    ids = [p["id"] for p in drawn]
    if not drawn or len(drawn) > MOST_PARTS or len(set(ids)) != len(ids):
        raise Failure(f"the drawing needs 1 to {MOST_PARTS} visible layers, each with its own name")
    by_id = {p["id"]: p for p in drawn}
    for part in drawn:
        chain, at = {part["id"]}, part["parent"]
        while at:
            if at not in by_id or at in chain:
                raise Failure(f"layer {part['id']}: its parent {at} is not a visible layer, or the parents form a ring")
            chain.add(at)
            at = by_id[at]["parent"]
    stray = sorted(set(pivots) - set(ids))
    for part in drawn:
        left, top, right, bottom = part["box"]
        if part["id"] in pivots:
            pivot, how = pivots[part["id"]], "pivot layer"
        else:
            pivot, how = ((left + right) / 2, (top + bottom) / 2), "middle"
            if part["parent"]:
                a, b, c, d = by_id[part["parent"]]["box"]
                l2, t2, r2, b2 = max(left, a), max(top, b), min(right, c), min(bottom, d)
                if l2 < r2 and t2 < b2:
                    pivot, how = ((l2 + r2) / 2, (t2 + b2) / 2), "overlap with parent"
        part["pivot_canvas"], part["pivot_from"] = pivot, how
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "parts").mkdir(exist_ok=True)
    parts = []
    for z, part in enumerate(reversed(drawn)):
        left, top = part["box"][:2]
        px, py = part["pivot_canvas"]
        origin = by_id[part["parent"]]["box"][:2] if part["parent"] else (0, 0)
        row = {"id": part["id"], "image": f"parts/{part['id']}.png", "pivot": [round(px - left, 2), round(py - top, 2)],
               "at": [round(px - origin[0], 2), round(py - origin[1], 2)], "z": z}
        if part["parent"]:
            row["parent"] = part["parent"]
        parts.append(row)
        part["picture"].save(OUT / "parts" / f"{part['id']}.png")
    rig = {"schema": RIG_SCHEMA, "size": [width, height], "fps": fps, "background": background, "parts": parts}
    (OUT / "rig.json").write_text(json.dumps(rig, indent=1) + "\n")
    # Put the parts back from the rig's own numbers and compare with the drawing flattened.
    rows = {r["id"]: r for r in parts}
    corner: dict[str, tuple[float, float]] = {}

    def place(name: str) -> tuple[float, float]:
        if name not in corner:
            row = rows[name]
            base = place(row["parent"]) if row.get("parent") else (0.0, 0.0)
            corner[name] = (base[0] + row["at"][0] - row["pivot"][0], base[1] + row["at"][1] - row["pivot"][1])
        return corner[name]

    rebuilt, flat = Image.new("RGBA", (width, height), (0, 0, 0, 0)), Image.new("RGBA", (width, height), (0, 0, 0, 0))
    for part in reversed(drawn):
        x, y = place(part["id"])
        layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        layer.paste(part["picture"], (round(x), round(y)))
        rebuilt = Image.alpha_composite(rebuilt, layer)
        whole = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        whole.paste(part["picture"], part["box"][:2])
        flat = Image.alpha_composite(flat, whole)
    same = rebuilt.tobytes() == flat.tobytes()
    report = {"schema": "render.puppet_layers.v1", "op": "puppet.from_layers", "rig": "out/rig.json",
              "size": [width, height], "parts": [{"id": p["id"], "parent": p["parent"], "box": list(p["box"]),
                                                  "pivot_from": p["pivot_from"]} for p in reversed(drawn)],
              "rest_matches_drawing": same, "pivot_layers_without_a_part": stray,
              "blend_modes_not_kept": blends}
    (OUT / "layers.json").write_text(json.dumps(report, indent=1) + "\n")
    if not same:
        raise Failure("the parts put back from the rig do not match the drawing: the rig was not written as usable")
    return report
