"""``measure.slides``: how dense each slide of a deck is, read from the .pptx itself: its words, its elements (text
boxes with words, pictures, charts and tables) and the share of the slide nothing covers. A slide over the word or
element limit, or with too little empty space, is named. Standard library only (a .pptx is a zip of XML)."""
from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path
from typing import Any, Iterator, Mapping
from xml.etree import ElementTree

OUT = Path("out")
SLIDES_MAX = 300
GRID = 100
DEFAULTS = {"max_words": 40, "max_elements": 6, "min_empty": 0.3}
SOLID = ("pic", "graphicFrame")


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The deck gave no result worth using."""


def _local(node: Any) -> str:
    return node.tag.rsplit("}", 1)[-1] if isinstance(node.tag, str) else ""


def _find(node: Any, name: str) -> Any:
    return next((n for n in node.iter() if _local(n) == name), None)


def _shapes(tree: Any) -> Iterator[Any]:
    for child in tree:
        kind = _local(child)
        if kind == "grpSp":
            yield from _shapes(child)
        elif kind in ("sp", *SOLID):
            yield child


def slide_order(deck: zipfile.ZipFile) -> list[str]:
    """The deck's slide files in showing order (the presentation's list through its relationships), else by number."""
    names = set(deck.namelist())
    try:
        links = {n.get("Id"): n.get("Target") for n in ElementTree.fromstring(deck.read("ppt/_rels/presentation.xml.rels"))}
        shown = [next(v for k, v in n.attrib.items() if k.endswith("}id"))
                 for n in ElementTree.fromstring(deck.read("ppt/presentation.xml")).iter() if _local(n) == "sldId"]
        order = ["ppt/" + links[i].lstrip("/").removeprefix("ppt/") for i in shown]
        if order and set(order) <= names:
            return order
    except (KeyError, StopIteration, ElementTree.ParseError):
        pass
    found = [n for n in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
    return sorted(found, key=lambda n: int(re.search(r"\d+", n.rsplit("/", 1)[1])[0]))


def read_slide(xml: bytes, wide: int, tall: int) -> dict[str, Any]:
    tree = _find(ElementTree.fromstring(xml), "spTree")
    cells = [[False] * GRID for _ in range(GRID)]
    words = elements = unplaced = 0
    for shape in (_shapes(tree) if tree is not None else ()):
        text = " ".join(n.text for n in shape.iter() if _local(n) == "t" and n.text)
        count = len(text.split())
        if not count and _local(shape) not in SOLID:
            continue                                  # an empty placeholder shows nothing
        words, elements = words + count, elements + 1
        box, off, ext = _find(shape, "xfrm"), None, None
        if box is not None:
            off, ext = _find(box, "off"), _find(box, "ext")
        if off is None or ext is None:
            unplaced += 1                             # its place comes from the layout, which this check does not read
            continue
        x0, y0 = int(off.get("x", 0)), int(off.get("y", 0))
        x1, y1 = x0 + int(ext.get("cx", 0)), y0 + int(ext.get("cy", 0))
        for row in range(max(0, y0 * GRID // tall), min(GRID, -(-y1 * GRID // tall))):
            for col in range(max(0, x0 * GRID // wide), min(GRID, -(-x1 * GRID // wide))):
                cells[row][col] = True
    covered = sum(map(sum, cells)) / GRID ** 2
    return {"words": words, "elements": elements, "empty": round(1 - covered, 3), "unplaced": unplaced}


def slides(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    unknown = set(params) - {"deck", *DEFAULTS}
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    limit = {k: type(v)(params.get(k, v)) for k, v in DEFAULTS.items()}
    try:
        with zipfile.ZipFile(str(params["deck"])) as deck:
            size = _find(ElementTree.fromstring(deck.read("ppt/presentation.xml")), "sldSz")
            wide, tall = int(size.get("cx")), int(size.get("cy"))
            order = slide_order(deck)
            if not 1 <= len(order) <= SLIDES_MAX:
                raise Failure(f"the deck has {len(order)} slides: this check reads 1 to {SLIDES_MAX}")
            rows = [read_slide(deck.read(name), wide, tall) for name in order]
    except (zipfile.BadZipFile, KeyError, OSError, ElementTree.ParseError, AttributeError, TypeError, ValueError):
        raise Failure(f"{params['deck']} is not a .pptx deck") from None
    for number, row in enumerate(rows, 1):
        over = [name for name, bad in (("words", row["words"] > limit["max_words"]),
                                       ("elements", row["elements"] > limit["max_elements"]),
                                       ("empty", not row["unplaced"] and row["empty"] < limit["min_empty"])) if bad]
        row.update(slide=number, over=over)
    dense = [row["slide"] for row in rows if row["over"]]
    report = {"op": "measure.slides", "slides": len(rows), "limits": limit, "per_slide": rows,
              "checks": [{"id": "density", "ok": not dense, "value": dense, "limit": [],
                          "note": "slides over the word or element limit, or under the empty share"}],
              "failed": ["density"] if dense else [], "verdict": "fail" if dense else "pass",
              "reads": "each slide's own shapes; a shape placed by its layout has no box here, so that slide's empty "
                       "share is not judged"}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "slides.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"verdict": report["verdict"], "slides": len(rows), "dense": dense}
