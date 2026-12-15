"""``measure.chart_truth``: whether a bar chart's drawn lengths are proportional to its data. The bars are read out of
the SVG (rectangles that stand on one baseline, as many as the data has values), each length is compared with its
value, and the numbers written in the figure's text are matched to the data. A truncated axis, a bar drawn by hand and
a stale label all fail here. Standard library only."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Mapping
from xml.etree import ElementTree

OUT = Path("out")
TRANSLATE = re.compile(r"\s*translate\(\s*(-?[\d.eE+-]+)[\s,]*(-?[\d.eE+-]+)?\s*\)\s*")
NUMBER = re.compile(r"-?\d[\d,]*\.?\d*")


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The figure or its data gave no result worth using."""


def _length(text: str | None) -> float | None:
    try:
        return float((text or "").strip().removesuffix("px"))
    except ValueError:
        return None


def read_svg(path: str) -> tuple[list[dict[str, Any]], list[str], int]:
    """The figure's rectangles (in the root's units, translations applied), its text, and how many rectangles sit
    under a transform this check does not read (scale, rotate, matrix)."""
    try:
        root = ElementTree.parse(path).getroot()
    except (ElementTree.ParseError, OSError):
        raise Failure(f"{path} is not an SVG file") from None
    rects, texts, unread = [], [], 0

    def walk(node: Any, dx: float, dy: float, readable: bool) -> None:
        nonlocal unread
        moved = node.get("transform")
        if moved:
            shift = TRANSLATE.fullmatch(moved)
            if shift:
                dx, dy = dx + float(shift[1]), dy + float(shift[2] or 0)
            else:
                readable = False
        tag = node.tag.rsplit("}", 1)[-1] if isinstance(node.tag, str) else ""
        if tag == "rect":
            x, y, w, h = (_length(node.get(k, "0" if k in "xy" else None)) for k in ("x", "y", "width", "height"))
            if not readable:
                unread += 1
            elif None not in (x, y, w, h) and w > 0 and h > 0:
                rects.append({"x": x + dx, "y": y + dy, "w": w, "h": h, "class": node.get("class", "")})
        elif tag == "text":
            texts.append("".join(node.itertext()))
        for child in node:
            walk(child, dx, dy, readable)
    walk(root, 0.0, 0.0, True)
    return rects, texts, unread


def read_values(path: str) -> list[float]:
    try:
        doc = json.loads(Path(path).read_text())
    except (ValueError, OSError):
        raise Failure(f"{path} is not JSON") from None
    rows = doc.get("values") if isinstance(doc, dict) else doc
    values = [row.get("value") if isinstance(row, dict) else row for row in rows] if isinstance(rows, list) else []
    if len(values) < 2 or not all(isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0 for v in values) \
            or not any(values):
        raise Failure(f"{path} holds no list of two or more values of zero or more (numbers, or rows with a value)")
    return [float(v) for v in values]


def bars(rects: list[dict[str, Any]], count: int) -> tuple[str, list[dict[str, Any]]] | None:
    """The ``count`` rectangles that stand on one baseline: upright bars share a bottom, lying bars share a left."""
    for way, base, along in (("vertical", lambda r: r["y"] + r["h"], "x"), ("horizontal", lambda r: r["x"], "y")):
        groups: dict[float, list[dict[str, Any]]] = {}
        for rect in rects:
            groups.setdefault(round(base(rect), 1), []).append(rect)
        for group in groups.values():
            if len(group) == count:
                return way, sorted(group, key=lambda r: r[along])
    return None


def chart_truth(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    unknown = set(params) - {"svg", "data", "tolerance", "mark_class", "labels"}
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    values = read_values(str(params["data"]))
    rects, texts, unread = read_svg(str(params["svg"]))
    named = params.get("mark_class")
    if named:
        rects = [r for r in rects if named in r["class"].split()]
    found = bars(rects, len(values))
    if found is None:
        raise Failure(f"found no {len(values)} bars on one baseline ({len(rects)} rectangles read, {unread} under a "
                      "scale, rotate or matrix transform this check does not read)")
    way, drawn = found
    lengths = [r["h"] if way == "vertical" else r["w"] for r in drawn]
    scale = sum(lengths) / sum(values)
    tolerance = float(params.get("tolerance", 0.02))
    rows = [{"value": v, "length": round(length, 3), "implied": round(length / scale, 4),
             "error": round(abs(length - scale * v) / (scale * max(values)), 4)} for v, length in zip(values, lengths)]
    worst = max(row["error"] for row in rows)
    written = [float(m.replace(",", "")) for text in texts for m in NUMBER.findall(text) if m.strip("-,.")]
    labelled = sum(1 for v in values if any(abs(v - w) <= 1e-9 * max(1.0, abs(v)) for w in written))
    checks = [{"id": "proportional", "ok": worst <= tolerance, "value": worst, "limit": tolerance,
               "note": "the largest gap between a bar's length and its value's share, as a share of the longest bar"}]
    if params.get("labels"):
        checks.append({"id": "labels", "ok": labelled == len(values), "value": labelled, "limit": len(values),
                       "note": "data values found as numbers in the figure's text"})
    report = {"op": "measure.chart_truth", "orientation": way, "bars": rows, "units_per_value": round(scale, 6),
              "values_in_text": labelled, "rects_unread": unread, "checks": checks,
              "failed": [c["id"] for c in checks if not c["ok"]],
              "verdict": "pass" if all(c["ok"] for c in checks) else "fail"}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "chart_truth.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"verdict": report["verdict"], "failed": report["failed"], "bars": len(rows), "worst_error": worst}
