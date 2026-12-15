"""``comic.balloons``: speech balloons placed on a comic page or webtoon strip, with tails and a checked reading order.

A reader follows the panels in a fixed order (left to right and top to bottom for most comics, right to left for
manga, top to bottom for a vertical strip) and, inside a panel, reads the balloons by the same rule: higher first,
then along the direction. A balloon placed out of that order makes the dialogue read in the wrong order, and a tail
that does not point at its speaker gives the line to the wrong person. Placing balloons near their speakers while
keeping the order is a label-placement problem with an order constraint (Chun et al. 2006; Cao, Lau and Chan 2014,
whose own layout is learned: this file uses a plain search). This file does it in Python with Pillow, no weights.

**Input.** ``layout`` is a JSON file: ``page`` (``width``, ``height`` in px), ``panels`` (``id`` and ``box``
``[x0, y0, x1, y1]``), ``lines`` in script order (``panel``, ``text``, ``kind``: ``speech`` default, ``thought``,
``shout`` or ``caption``, and for all but captions ``speaker``, the ``[x, y]`` of the speaker's mouth), and optional
``keep_out`` boxes (faces, hands, the thing the panel is about) no balloon may cover. ``direction`` is ``ltr``
(default), ``rtl`` (manga) or ``vertical`` (a webtoon strip).

**Panel order.** Panels are grouped into rows (a panel joins the row whose vertical span holds its centre), rows read
top to bottom and each row along the direction; ``vertical`` reads by top edge only. The order is reported, so a
layout that reads differently from the script is visible before any balloon is drawn.

**Placement.** Each line's text is wrapped to a width that makes its balloon about ``ASPECT`` times as wide as tall
(``font_px`` default 32, measured with the font given, else DejaVu Sans, else Pillow's own), then placed by trying a
grid of positions inside its panel and keeping the best: inside the panel by ``PANEL_PAD`` px, covering no speaker
point, no ``keep_out`` box and no other balloon, read after the panel's previous balloon (lower, or level and further
along the direction), and then as high in the panel and as near its speaker as possible. A caption is a box at the
panel's first corner. A line that no position can hold is placed at its best place anyway and named in ``problems``.

**Tails.** A tail is a narrow triangle from the balloon's edge toward its speaker, stopping ``tail_gap`` px (default
24) short of the speaker point, so it points without touching; a thought gets three shrinking circles instead; a
caption gets none.

**Checks.** The reading order of the placed balloons is computed from their positions by the same rule and compared
with the script; each tail's direction is compared with the direction to its speaker (``tail_error_deg``); overlaps,
covered speakers and covered ``keep_out`` boxes are counted. ``out/balloons.json`` holds them all with every balloon's
box, centre, tail tip and lines; ``ok`` is true only when the order matches and nothing overlaps or covers.

**Outputs.** ``out/balloons.svg`` (the page size, balloons and tails as shapes, lettering as live ``<text>`` lines,
to lay over the art in an SVG page), ``out/balloons.png`` (the same, drawn on a transparent page) and
``out/balloons.json``.

``tool_run.py`` loads this file beside itself in the graphics interpreter (Pillow).
"""
from __future__ import annotations

import json
import math
from collections.abc import Mapping
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

OUT = Path("out")
ASPECT = 1.6
PANEL_PAD = 12
GRID = 24
MAX_LINES = 200
MAX_SIDE = 20000
KINDS = ("speech", "thought", "shout", "caption")
DIRECTIONS = ("ltr", "rtl", "vertical")
FONT_NAMES = ("DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
KNOWN = frozenset({"layout", "font", "font_px", "tail_gap", "direction"})


class Absent(Exception):
    """The image lacks Pillow."""


class Refusal(Exception):
    """The call cannot be laid out as asked."""


class Failure(Exception):
    """The layout gave nothing to place."""


def box_of(value: Any, what: str) -> tuple[float, float, float, float]:
    try:
        x0, y0, x1, y1 = (float(v) for v in value)
    except (TypeError, ValueError):
        raise Failure(f"{what} is [x0, y0, x1, y1]") from None
    if not (x1 > x0 and y1 > y0):
        raise Failure(f"{what} has x1 > x0 and y1 > y0")
    return x0, y0, x1, y1


def overlap(a: tuple[float, ...], b: tuple[float, ...]) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def inside(point: tuple[float, float], box: tuple[float, ...]) -> bool:
    return box[0] <= point[0] <= box[2] and box[1] <= point[1] <= box[3]


def reading_order(boxes: list[tuple[float, float, float, float]], direction: str) -> list[int]:
    """The indices of ``boxes`` in reading order: rows by vertical overlap of centres, top to bottom, then along the
    direction; ``vertical`` by top edge, then left to right."""
    if direction == "vertical":
        return sorted(range(len(boxes)), key=lambda i: (boxes[i][1], boxes[i][0]))
    rows: list[list[int]] = []
    for i in sorted(range(len(boxes)), key=lambda i: boxes[i][1]):
        cy = (boxes[i][1] + boxes[i][3]) / 2
        for row in rows:
            top, bottom = min(boxes[j][1] for j in row), max(boxes[j][3] for j in row)
            if top <= cy <= bottom and boxes[i][1] < bottom:
                row.append(i)
                break
        else:
            rows.append([i])
    sign = -1 if direction == "rtl" else 1
    return [i for row in rows for i in sorted(row, key=lambda j: sign * (boxes[j][0] + boxes[j][2]) / 2)]


def reads_after(prev: tuple[float, ...], box: tuple[float, ...], direction: str) -> bool:
    """Whether ``box`` reads after ``prev`` in one panel: its centre lower than ``prev``'s bottom, or level with it
    and further along the direction (vertical: lower top edge)."""
    pcx = (prev[0] + prev[2]) / 2
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    if direction == "vertical":
        return box[1] > prev[1]
    if cy > prev[3]:
        return True
    level = prev[1] <= cy <= prev[3]
    return level and ((cx > pcx) if direction == "ltr" else (cx < pcx))


def wrap(text: str, font: Any, font_px: int) -> list[str]:
    """``text`` broken into lines so its block is about ``ASPECT`` times as wide as tall."""
    words = text.split()
    if not words:
        return [""]
    total = font.getlength(text)
    line_h = font_px * 1.2
    width = max(max(font.getlength(w) for w in words), math.sqrt(total * line_h * ASPECT))
    lines, current = [], ""
    for word in words:
        trial = f"{current} {word}".strip()
        if current and font.getlength(trial) > width:
            lines.append(current)
            current = word
        else:
            current = trial
    lines.append(current)
    return lines


def ellipse_point(cx: float, cy: float, rx: float, ry: float, toward: tuple[float, float]) -> tuple[float, float, float]:
    """The point of the ellipse on the ray from its centre toward ``toward``, and that ray's angle in radians."""
    angle = math.atan2(toward[1] - cy, toward[0] - cx)
    c, s = math.cos(angle), math.sin(angle)
    r = 1.0 / math.sqrt((c / rx) ** 2 + (s / ry) ** 2)
    return cx + r * c, cy + r * s, angle


def place(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/balloons.svg``, ``out/balloons.png`` and ``out/balloons.json``."""
    try:
        from PIL import Image, ImageDraw, ImageFont  # noqa: PLC0415
    except ImportError:
        raise Absent("this image lacks Pillow") from None
    unknown = sorted(set(params) - KNOWN)
    if unknown:
        raise Refusal(f"params.{unknown[0]} is not a setting of comic.balloons")
    font_px = int(params.get("font_px", 32))
    gap = float(params.get("tail_gap", 24))
    if not 8 <= font_px <= 200 or not 0 <= gap <= 400:
        raise Refusal("params.font_px is 8 to 200 and params.tail_gap 0 to 400")
    name = str(params.get("layout") or "")
    try:
        layout = json.loads(Path(name).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise Failure(f"{name} is not a JSON layout this op reads") from None
    if not isinstance(layout, dict):
        raise Failure(f"{name} is an object with page, panels and lines")
    direction = str(params.get("direction") or layout.get("direction") or "ltr")
    if direction not in DIRECTIONS:
        raise Refusal(f"params.direction is one of {', '.join(DIRECTIONS)}")
    page = layout.get("page") or {}
    try:
        width, height = int(page["width"]), int(page["height"])
    except (KeyError, TypeError, ValueError):
        raise Failure("layout.page is {width, height} in px") from None
    if not (64 <= width <= MAX_SIDE and 64 <= height <= MAX_SIDE * 4):
        raise Failure(f"layout.page is 64 to {MAX_SIDE} px wide and up to {MAX_SIDE * 4} px tall")
    panels = layout.get("panels") or []
    if not panels:
        raise Failure("layout.panels names at least one panel")
    boxes = {str(p.get("id")): box_of(p.get("box"), f"panel {p.get('id')}") for p in panels}
    if len(boxes) != len(panels):
        raise Failure("every panel has its own id")
    lines = layout.get("lines") or []
    if not 1 <= len(lines) <= MAX_LINES:
        raise Failure(f"layout.lines holds 1 to {MAX_LINES} lines in script order")
    keep_out = [box_of(b, "a keep_out box") for b in (layout.get("keep_out") or [])]
    font = None
    for candidate in ([str(params["font"])] if params.get("font") else []) + list(FONT_NAMES):
        try:
            font = ImageFont.truetype(candidate, font_px)
            font_name = Path(candidate).name
            break
        except OSError:
            continue
    if font is None:
        if params.get("font"):
            raise Failure(f"{params['font']} is not a font this image reads")
        font, font_name = ImageFont.load_default(font_px), "Pillow default"

    ids = list(boxes)
    panel_order = [ids[i] for i in reading_order([boxes[k] for k in ids], direction)]
    rank = {pid: n for n, pid in enumerate(panel_order)}
    speakers = [tuple(float(v) for v in line["speaker"]) for line in lines
                if isinstance(line, dict) and line.get("kind", "speech") != "caption" and line.get("speaker")]
    placed: list[dict[str, Any]] = []
    problems: list[str] = []
    last_in_panel: dict[str, tuple[float, ...]] = {}
    line_h = font_px * 1.2
    for number, line in enumerate(lines):
        if not isinstance(line, dict) or str(line.get("panel")) not in boxes:
            raise Failure(f"line {number + 1} names a panel of layout.panels")
        kind = str(line.get("kind") or "speech")
        if kind not in KINDS:
            raise Failure(f"line {number + 1}'s kind is one of {', '.join(KINDS)}")
        pid, panel = str(line["panel"]), boxes[str(line["panel"])]
        speaker = None
        if kind != "caption":
            try:
                speaker = (float(line["speaker"][0]), float(line["speaker"][1]))
            except (KeyError, TypeError, ValueError, IndexError):
                raise Failure(f"line {number + 1} ({kind}) names its speaker as [x, y]") from None
        text_lines = wrap(str(line.get("text") or ""), font, font_px)
        text_w = max(font.getlength(t) for t in text_lines)
        text_h = line_h * len(text_lines)
        if kind == "caption":
            bw, bh = text_w + font_px, text_h + font_px * 0.6
        else:   # the ellipse that holds the text block's corners: sqrt(2) of each half side, with a margin
            bw, bh = (text_w / 2 * math.sqrt(2) + font_px * 0.5) * 2, (text_h / 2 * math.sqrt(2) + font_px * 0.4) * 2
        x0, y0 = panel[0] + PANEL_PAD, panel[1] + PANEL_PAD
        x1, y1 = panel[2] - PANEL_PAD - bw, panel[3] - PANEL_PAD - bh
        prev = last_in_panel.get(pid)
        best, best_score, best_clean = None, math.inf, False
        if x1 < x0 or y1 < y0:
            problems.append(f"line {number + 1}'s balloon ({bw:.0f}x{bh:.0f} px) is larger than panel {pid}")
            x1, y1 = max(x0, x1), max(y0, y1)
        corner_x = x1 if direction == "rtl" else x0
        candidates = [(corner_x, y0)] if kind == "caption" else [
            (x0 + (x1 - x0) * i / GRID, y0 + (y1 - y0) * j / GRID) for j in range(GRID + 1) for i in range(GRID + 1)]
        for cx0, cy0 in candidates:
            box = (cx0, cy0, cx0 + bw, cy0 + bh)
            faults = 0
            faults += sum(inside(s, box) for s in speakers) * 4
            faults += sum(overlap(box, k) for k in keep_out) * 3
            faults += sum(overlap(box, other["box"]) for other in placed) * 5
            if prev is not None and not reads_after(prev, box, direction):
                faults += 6
            centre = (cx0 + bw / 2, cy0 + bh / 2)
            far = math.hypot(centre[0] - speaker[0], centre[1] - speaker[1]) if speaker else 0.0
            score = faults * 1e6 + (cy0 - panel[1]) * 1.0 + far * 0.6
            if score < best_score:
                best, best_score, best_clean = box, score, faults == 0
        assert best is not None
        if not best_clean:
            problems.append(f"line {number + 1} in panel {pid} found no place that keeps the order and covers nothing")
        last_in_panel[pid] = best
        cx, cy = (best[0] + best[2]) / 2, (best[1] + best[3]) / 2
        entry = {"line": number + 1, "panel": pid, "kind": kind, "box": [round(v, 1) for v in best],
                 "centre": [round(cx, 1), round(cy, 1)], "lines": text_lines, "font_px": font_px,
                 "speaker": list(speaker) if speaker else None, "tail": None}
        if speaker is not None and kind != "caption":
            rx, ry = bw / 2, bh / 2
            ex, ey, angle = ellipse_point(cx, cy, rx, ry, speaker)
            reach = math.hypot(speaker[0] - ex, speaker[1] - ey)
            if inside(speaker, best) or reach <= gap:
                entry["tail"] = {"tip": [round(ex, 1), round(ey, 1)], "base": [round(ex, 1), round(ey, 1)],
                                 "error_deg": 0.0, "gap_px": round(reach, 1)}
            else:
                tip = (ex + (reach - gap) * math.cos(angle), ey + (reach - gap) * math.sin(angle))
                tail_dir = math.atan2(tip[1] - cy, tip[0] - cx)
                to_speaker = math.atan2(speaker[1] - cy, speaker[0] - cx)
                err = abs((math.degrees(tail_dir - to_speaker) + 180) % 360 - 180)
                entry["tail"] = {"tip": [round(tip[0], 1), round(tip[1], 1)], "base": [round(ex, 1), round(ey, 1)],
                                 "angle_deg": round(math.degrees(angle), 2), "error_deg": round(err, 3),
                                 "gap_px": round(math.hypot(speaker[0] - tip[0], speaker[1] - tip[1]), 1)}
        entry["rank"] = (rank[pid], len([p for p in placed if p["panel"] == pid]))
        placed.append(entry)

    # The order a reader takes from the positions alone: panels in their order, then balloons by the same rule.
    read: list[int] = []
    for pid in panel_order:
        mine = [i for i, p in enumerate(placed) if p["panel"] == pid]
        read += [mine[k] for k in reading_order([tuple(placed[i]["box"]) for i in mine], direction)]
    script = sorted(range(len(placed)), key=lambda i: placed[i]["rank"])
    order_ok = read == script
    if not order_ok:
        problems.append("the balloons read in the order " + ", ".join(str(placed[i]["line"]) for i in read)
                        + ", not the script's " + ", ".join(str(placed[i]["line"]) for i in script))
    script_panels = []
    for line in lines:
        if str(line["panel"]) not in script_panels:
            script_panels.append(str(line["panel"]))
    panels_ok = [p for p in panel_order if p in script_panels] == script_panels
    if not panels_ok:
        problems.append("the script visits panels " + ", ".join(script_panels) + " but the page reads "
                        + ", ".join(panel_order))
    overlaps = sum(overlap(tuple(a["box"]), tuple(b["box"])) for i, a in enumerate(placed) for b in placed[i + 1:])
    covered = sum(inside(s, tuple(p["box"])) for p in placed for s in speakers)
    covered_keep = sum(overlap(tuple(p["box"]), k) for p in placed for k in keep_out)

    page_im = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(page_im)
    stroke = max(2, font_px // 10)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">']
    for p in placed:
        x0b, y0b, x1b, y1b = p["box"]
        cx, cy = p["centre"]
        heavy = stroke * 2 if p["kind"] == "shout" else stroke
        tail = p["tail"]
        if p["kind"] == "caption":
            draw.rectangle((x0b, y0b, x1b, y1b), fill=(255, 250, 220, 255), outline=(0, 0, 0, 255), width=stroke)
            svg.append(f'<rect x="{x0b}" y="{y0b}" width="{x1b - x0b:.1f}" height="{y1b - y0b:.1f}" '
                       f'fill="#fffadc" stroke="#000" stroke-width="{stroke}"/>')
        else:
            if tail and tail["tip"] != tail["base"] and p["kind"] != "thought":
                angle = math.radians(tail["angle_deg"])
                half = min(x1b - x0b, y1b - y0b) * 0.12
                bx, by = cx + 0.6 * (tail["base"][0] - cx), cy + 0.6 * (tail["base"][1] - cy)
                a = (bx - half * math.sin(angle), by + half * math.cos(angle))
                b = (bx + half * math.sin(angle), by - half * math.cos(angle))
                tri = [a, tuple(tail["tip"]), b]
                draw.polygon(tri, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=heavy)
                svg.append('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in tri)
                           + f'" fill="#fff" stroke="#000" stroke-width="{heavy}"/>')
            if tail and p["kind"] == "thought" and tail["tip"] != tail["base"]:
                for k, t in enumerate((0.35, 0.65, 0.95)):
                    px_ = tail["base"][0] + t * (tail["tip"][0] - tail["base"][0])
                    py_ = tail["base"][1] + t * (tail["tip"][1] - tail["base"][1])
                    r = font_px * (0.5 - 0.13 * k)
                    draw.ellipse((px_ - r, py_ - r, px_ + r, py_ + r), fill=(255, 255, 255, 255),
                                 outline=(0, 0, 0, 255), width=stroke)
                    svg.append(f'<circle cx="{px_:.1f}" cy="{py_:.1f}" r="{r:.1f}" fill="#fff" stroke="#000" '
                               f'stroke-width="{stroke}"/>')
            draw.ellipse((x0b, y0b, x1b, y1b), fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=heavy)
            svg.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{(x1b - x0b) / 2:.1f}" ry="{(y1b - y0b) / 2:.1f}" '
                       f'fill="#fff" stroke="#000" stroke-width="{heavy}"/>')
            if tail and tail["tip"] != tail["base"] and p["kind"] != "thought":   # the seam where the tail joins
                draw.ellipse((x0b + heavy, y0b + heavy, x1b - heavy, y1b - heavy), fill=(255, 255, 255, 255))
        top = cy - line_h * len(p["lines"]) / 2
        svg.append(f'<text font-family="DejaVu Sans, sans-serif" font-size="{font_px}" text-anchor="middle">')
        for k, text in enumerate(p["lines"]):
            y = top + line_h * k + font_px * 0.95
            draw.text((cx, y), text, font=font, fill=(0, 0, 0, 255), anchor="ms")
            svg.append(f'<tspan x="{cx}" y="{y:.1f}">{escape(text)}</tspan>')
        svg.append("</text>")
    svg.append("</svg>\n")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "balloons.svg").write_text("".join(svg), encoding="utf-8")
    page_im.save(OUT / "balloons.png")
    for p in placed:
        p.pop("rank")
    worst = max((p["tail"]["error_deg"] for p in placed if p["tail"]), default=0.0)
    ok = order_ok and panels_ok and not overlaps and not covered and not covered_keep and not problems
    report = {"schema": "render.comic_balloons.v1", "op": "comic.balloons", "page": [width, height],
              "direction": direction, "font": font_name, "font_px": font_px, "tail_gap_px": gap,
              "panel_order": panel_order, "reading_order": [placed[i]["line"] for i in read],
              "order_ok": order_ok, "panels_ok": panels_ok, "overlaps": overlaps, "speakers_covered": covered,
              "keep_out_covered": covered_keep, "tail_error_deg_max": worst, "balloons": placed,
              "problems": problems, "ok": ok, "outputs": ["out/balloons.svg", "out/balloons.png", "out/balloons.json"]}
    (OUT / "balloons.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return report
