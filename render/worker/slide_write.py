"""``slides.write``: a deck's slides and speaker notes written as a .pptx with python-pptx (MIT). The deck is a JSON
file: a title, lines of text and at most one picture a slide, and its notes. Every piece is placed as its own box, so
the file opens the same in PowerPoint, Keynote and Google Slides, and ``measure.slides`` can read each box back."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
SLIDES_MAX = 200
LINES_MAX = 12
#: Slide sizes in inches.
SIZES = {"16:9": (13.333, 7.5), "4:3": (10.0, 7.5)}
MARGIN, TITLE_HEIGHT, TITLE_PT, BODY_PT = 0.6, 1.2, 36, 22


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The deck gave no result worth using."""


def read_deck(path: str) -> tuple[tuple[float, float], list[dict[str, Any]]]:
    """The deck file checked: its size in inches and its slides as ``{title, lines: [(text, level)], notes, image}``."""
    try:
        doc = json.loads(Path(path).read_text())
        size, rows = SIZES[doc.get("size", "16:9")], doc["slides"]
        slides = []
        for row in rows:
            lines = [(b, 0) if isinstance(b, str) else (b["text"], int(b.get("level", 0))) for b in row.get("bullets") or []]
            if not all(isinstance(t, str) and 0 <= level <= 2 for t, level in lines) or len(lines) > LINES_MAX:
                raise ValueError
            slide = {"title": row.get("title") or "", "lines": lines, "notes": row.get("notes") or "", "image": row.get("image")}
            if not all(isinstance(slide[k], str) for k in ("title", "notes")) or not (slide["title"] or lines or slide["image"]):
                raise ValueError
            slides.append(slide)
    except (ValueError, OSError, KeyError, TypeError, AttributeError):
        raise Failure(f"{path} is not a deck: {{size: 16:9 or 4:3, slides: [{{title, bullets (up to {LINES_MAX} lines, "
                      "or {text, level 0 to 2}), notes, image}]}, each slide with a title, a line or a picture") from None
    if not 1 <= len(slides) <= SLIDES_MAX:
        raise Failure(f"the deck has {len(slides)} slides: this op writes 1 to {SLIDES_MAX}")
    return size, slides


def write(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    try:
        import pptx
        from pptx.util import Inches, Pt
    except ImportError:
        raise Absent("this image carries no python-pptx") from None
    unknown = set(params) - {"deck", "images"}
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    (wide, tall), slides = read_deck(str(params["deck"]))
    given = set(params.get("images") or [])
    missing = [s["image"] for s in slides if s["image"] and s["image"] not in given]
    if missing:
        raise Failure(f"the deck names the picture {missing[0]}, which is not one of params.images")
    deck = pptx.Presentation()
    deck.slide_width, deck.slide_height = int(round(Inches(wide), -3)), int(round(Inches(tall), -3))
    if (wide, tall) != SIZES["4:3"]:
        deck.element.sldSz.attrib.pop("type", None)     # the starting file calls itself a 4:3 screen
    blank = deck.slide_layouts[6]
    listed = []
    for row in slides:
        slide = deck.slides.add_slide(blank)
        text_wide = (wide - 2 * MARGIN) / 2 - 0.2 if row["image"] and row["lines"] else wide - 2 * MARGIN
        top = MARGIN
        if row["title"]:
            frame = slide.shapes.add_textbox(Inches(MARGIN), Inches(top), Inches(wide - 2 * MARGIN), Inches(TITLE_HEIGHT)).text_frame
            frame.word_wrap = True
            frame.paragraphs[0].text = row["title"]
            frame.paragraphs[0].font.size, frame.paragraphs[0].font.bold = Pt(TITLE_PT), True
            top += TITLE_HEIGHT + 0.2
        if row["lines"]:
            # The box is as tall as its lines need (about half a point size a letter, 1.2 a line), so a reader of
            # the file sees how much of the slide the words take, not a box that always fills it.
            rows = sum(-(-max(1, len(text)) // max(1, int(text_wide * 72 / (0.5 * (BODY_PT - 2 * level)))))
                       * (BODY_PT - 2 * level) for text, level in row["lines"])
            body_tall = min(tall - top - MARGIN, rows * 1.2 / 72 + 0.2)
            frame = slide.shapes.add_textbox(Inches(MARGIN), Inches(top), Inches(text_wide), Inches(body_tall)).text_frame
            frame.word_wrap = True
            for i, (text, level) in enumerate(row["lines"]):
                line = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
                line.text, line.level = text, level
                line.font.size = Pt(BODY_PT - 2 * level)
        if row["image"]:
            try:
                from PIL import Image
                with Image.open(row["image"]) as opened:
                    across, down = opened.size
            except (ImportError, OSError, ValueError):
                raise Failure(f"{row['image']} is not a picture") from None
            left = MARGIN + (text_wide + 0.4 if row["lines"] else 0)
            room_w, room_h = wide - MARGIN - left, tall - top - MARGIN
            scale = min(room_w / across, room_h / down)
            w, h = across * scale, down * scale
            slide.shapes.add_picture(row["image"], Inches(left + (room_w - w) / 2), Inches(top + (room_h - h) / 2), Inches(w), Inches(h))
        if row["notes"]:
            slide.notes_slide.notes_text_frame.text = row["notes"]
        words = len(" ".join([row["title"], *[t for t, _ in row["lines"]]]).split())
        listed.append({"slide": len(listed) + 1, "words": words, "lines": len(row["lines"]), "picture": bool(row["image"]),
                       "notes_words": len(row["notes"].split())})
    OUT.mkdir(parents=True, exist_ok=True)
    deck.save(str(OUT / "deck.pptx"))
    (OUT / "deck.json").write_text(json.dumps({"op": "slides.write", "size_in": [wide, tall], "slides": listed}, indent=1) + "\n")
    return {"slides": len(listed), "pictures": sum(1 for s in listed if s["picture"])}
