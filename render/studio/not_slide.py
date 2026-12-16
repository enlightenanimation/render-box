"""The not-slide check: a film frame must read as a lit scene with depth, never as a slide, web page or UI.

Three layers, cheapest first. **Lints** read what made the frame (the shot card, the image prompt, the page's HTML
and the FFmpeg arguments) and fail on anything that builds a slide: a caption carrier, a "title card" prompt, a
``<h1>``, a bordered box, a ``drawtext`` filter. **Pixel checks** read the frames themselves: words Tesseract can
read that are not on the card's diegetic list, large flat single-colour rectangles, a depth map with too few layers
and picture that does not move. **The vote** is the stage ballot's slide question ("Photographed or painted scene
with depth, or slide, web page or UI?"), so it costs no extra call; ``decide`` joins it with the report.

No single pixel check fails a shot. Piano keys, strings, dark frames and flat-shaded 2D skies all look a little like a
slide to one check, so a failure needs either a majority of slide votes or one vote plus two distinct checks, and
two checks with no vote escalate to a person rather than pass silently. Lints fail outright: a prompt that asks for a
caption is wrong whatever the picture looks like.

Command: ``not-slide <spec.json>`` writes ``out/report.json``, a ``studio.report.v1`` envelope of ``kind:
"not_slide"`` with ``pixel``, ``exempted`` and ``checks_hit`` beside the checks.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from collections.abc import Iterable, Mapping, Sequence
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from . import media
from .canon import NOT_MEASURED, Problem, blockers_failed, digest, make_report, not_measured, problem, sha256_file
from .canon import check as check_row

IN_SCHEMA = "studio.not_slide_in.v1"
SHOT_SCHEMA = "studio.shot.v1"
PROPS_SCHEMA = "studio.props.v1"
USAGE = "usage: studio_main.py not-slide <spec.json>   (writes out/report.json)"

#: Every limit this check applies. A spec's ``thresholds`` may override any of them; the report carries the set used.
NOT_SLIDE_DEFAULTS: dict[str, Any] = {
    "ocr_conf_floor": 80,          # Tesseract word confidence (0..100) below which a word is noise
    "ocr_min_len": 3,              # letters a word needs before it counts as text
    "ocr_alpha_share": 0.8,        # share of a word's characters that are letters ("mostly alphabetic")
    "ocr_width_px": 1280,          # video frames are read at this width for OCR
    "rect_width_px": 320,          # frames are scaled to this width before the rectangle search
    "rect_min_area": 0.10,         # share of the frame a flat rectangle must cover to count
    "rect_max_std": 2.0,           # largest per-channel standard deviation inside a "single-colour" rectangle
    "rect_min_luma": 20,           # rectangles darker than this are night or shadow, not a slide background
    "rect_flat_tol": 3,            # a pixel is flat when every neighbour is within this many levels
    "rect_colours": 6,             # most common flat colours searched for a rectangle
    "depth_min_bands": 3,          # a scene has at least foreground, midground and background
    "depth_bins": 10,              # depth histogram bins across the map's own range
    "depth_band_share": 0.03,      # share of pixels a bin needs to be a band
    "depth_min_range": 0.02,       # depth range (share of full scale) under which the map is one plane
    "static_frames": 24,           # a still run this long outside a declared hold is a held slide
    "freeze_noise_db": -60.0,      # freezedetect noise floor
    "title_credit_max_s": 8.0,     # title and credit cards together stay under this
}

KINDS = ("shot", "title", "credit")
CARRIERS = ("composition", "performance", "prop", "light", "sound", "cut")
#: What a card may never say carries its story: each is text or interface laid over the picture.
BANNED_CARRIERS = ("caption", "overlay", "card", "ui")
ROUTES = ("A", "B", "C", "E", "2D")
PIXEL_CHECKS = ("ocr", "rectangle", "depth", "static")
PIXEL_TOOLS = {"ocr": "tesseract", "rectangle": "numpy", "depth": "numpy", "static": "ffmpeg freezedetect"}
LINTS = ("card", "budget", "prompt", "dom", "ffmpeg")
#: Words that ask an image model for a designed layout rather than a photographed or painted scene.
BANNED_PROMPT_WORDS = ("slide", "card", "title", "label", "caption", "panel", "layout", "UI", "infographic",
                       "poster", "grid")
#: Phrases that ask one call for more than one frame (each call makes one frame, so it can be judged alone).
MULTI_FRAME = re.compile(r"\b(?:storyboard|triptych|diptych|split[- ]screen|collage|contact sheet|"
                         r"(?:\d+|two|three|four|five|six|several|multiple)\s+(?:frames|images|shots|views))\b", re.I)
QUOTED = re.compile(r"\"([^\"]+)\"|“([^”]+)”|‘([^’]+)’")
#: Elements that are interface or document structure, never a picture.
UI_ELEMENTS = frozenset({"text", "foreignobject", "h1", "h2", "h3", "h4", "h5", "h6", "button", "input", "table",
                         "ul", "ol"})
#: Elements whose content is never drawn in the frame (the tab title, inert templates), so the DOM lint skips them.
NOT_RENDERED = frozenset({"title", "template"})
VOID_ELEMENTS = frozenset({"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source",
                           "track", "wbr"})
UI_STYLE = re.compile(r"(?<![\w-])(border(?:-(?:top|right|bottom|left|radius))?|box-shadow)\s*:\s*([^;}\"']*)", re.I)
CANVAS_TEXT = re.compile(r"\b(fillText|strokeText)\s*\(\s*(?:([\"'`])(.*?)\2)?")
#: Filters that burn text, subtitles or a tiled board into the picture, or draw sound as a picture.
BANNED_FILTERS = frozenset({"drawtext", "subtitles", "ass", "tile", "showwavespic", "showspectrumpic"})
FILTER_FLAGS = frozenset({"vf", "af", "filter", "filter_complex", "lavfi"})

# not_applicable reasons, the fixed list
NA_TITLE = "title and credit cards carry text by design"
NA_NO_PROMPT = "the card has no prompt"
NA_NO_HTML = "no HTML given"
NA_NO_RECEIPTS = "no receipts given"
NA_UNTIMED = "the shot card has no valid fps and duration_frames"
NA_NO_PICTURE = "no boards or video given"
NA_NO_DEPTH = "no depth maps given"
NA_NO_VIDEO = "no video given"
NA_BAD_CARD = "the shot card is invalid, so its frames are not read"


class NotSlideError(ValueError):
    """A spec this check refuses; the message says what to change."""


def _words(text: str) -> set[str]:
    """The lowercase words of ``text``, so diegetic text and OCR compare word by word."""
    return {w.lower() for w in re.findall(r"[^\W\d_]+", text)}


def _is_title(card: Mapping[str, Any]) -> bool:
    """Title and credit cards may carry text; every text rule stops at them."""
    return card.get("kind") in ("title", "credit")


def _is_timed(card: Mapping[str, Any]) -> bool:
    """True when a card has a positive number ``fps`` and a whole ``duration_frames``, so its length can be read."""
    fps, frames = card.get("fps"), card.get("duration_frames")
    return (isinstance(fps, (int, float)) and not isinstance(fps, bool) and fps > 0
            and isinstance(frames, int) and not isinstance(frames, bool))


# -- the shot card ---------------------------------------------------------------------------------------------------

def _lit_props(props: Mapping[str, Any] | None) -> set[str]:
    """The text of every prop that is lit and in perspective: the only places a frame may show words."""
    rows = (props or {}).get("props") or []
    return {str(p["text"]).casefold() for p in rows if isinstance(p, Mapping) and p.get("text")
            and p.get("lit") is True and p.get("in_perspective") is True}


def _span_problems(holds: Any, duration: int) -> list[Problem]:
    """Problems of ``holds``: each ``[f0, f1]`` whole frames inside the shot, ``f0 <= f1``."""
    if not isinstance(holds, list):
        return [problem("card_holds", "holds is a list of [f0, f1]", "holds")]
    return [problem("card_holds", f"hold {i} is [f0, f1] with 0 <= f0 <= f1 < {duration}", f"holds[{i}]")
            for i, h in enumerate(holds)
            if not (isinstance(h, list) and len(h) == 2 and all(isinstance(f, int) and not isinstance(f, bool)
                                                                 for f in h) and 0 <= h[0] <= h[1] < duration)]


def _exempt_problems(exempt: Any) -> list[Problem]:
    """Problems of ``exempt``: each names a pixel check, says why, and may limit itself to a frame region."""
    if not isinstance(exempt, list):
        return [problem("card_exempt", "exempt is a list of {check, reason, region?}", "exempt")]
    found = []
    for i, e in enumerate(exempt):
        if not isinstance(e, Mapping) or e.get("check") not in PIXEL_CHECKS:
            found.append(problem("card_exempt", f"exempt check is one of {PIXEL_CHECKS}", f"exempt[{i}].check"))
        elif not isinstance(e.get("reason"), str) or not e["reason"].strip():
            found.append(problem("card_exempt", "an exemption says why", f"exempt[{i}].reason"))
        elif "region" in e and not _is_region(e["region"]):
            found.append(problem("card_exempt", "region is [x0, y0, x1, y1] as shares of the frame",
                                 f"exempt[{i}].region"))
    return found


def _is_region(value: Any) -> bool:
    """True for ``[x0, y0, x1, y1]`` shares of the frame with ``x0 < x1`` and ``y0 < y1``."""
    return (isinstance(value, list) and len(value) == 4 and all(isinstance(v, (int, float)) and not isinstance(v, bool)
                                                                and 0 <= v <= 1 for v in value)
            and value[0] < value[2] and value[1] < value[3])


def _phrase(text: Any) -> list[str]:
    """One pattern matching ``text`` as written, or none when it is not a non-empty string."""
    return [re.escape(text.strip())] if isinstance(text, str) and text.strip() else []


def _lens_names(card: Mapping[str, Any]) -> list[str]:
    """Patterns by which a prompt may name the card's lens: the string as written, or a focal length such as
    ``50`` read as "50mm" or "50 mm". Empty when the card gives no usable lens."""
    lens = card.get("lens")
    if isinstance(lens, (int, float)) and not isinstance(lens, bool) and lens > 0:
        return [rf"\b{lens:g}\s*mm\b"]
    return _phrase(lens)


def _light_names(card: Mapping[str, Any]) -> list[str]:
    """Patterns by which a prompt may name the card's light: the kit string as written, or, for a kit object, what
    its key light is (``key.source``) or what motivates it (``key.motivated_by``). Empty when the card names none."""
    kit = card.get("light_kit")
    if not isinstance(kit, Mapping):
        return _phrase(kit)
    key = kit.get("key") if isinstance(kit.get("key"), Mapping) else {}
    return _phrase(key.get("source")) + _phrase(key.get("motivated_by")) if _phrase(kit.get("kit")) else []


def validate_card(card: Any, props: Mapping[str, Any] | None = None) -> list[Problem]:
    """Problems of a ``studio.shot.v1`` card. Its story carrier is never a caption, overlay, card or UI, and each
    line of ``diegetic_text`` must be a lit, in-perspective prop in ``props`` (``studio.props.v1``)."""
    if not isinstance(card, Mapping):
        return [problem("card", "a shot card is an object", "")]
    found: list[Problem] = []
    if card.get("schema") != SHOT_SCHEMA:
        found.append(problem("schema", f"schema is {SHOT_SCHEMA}", "schema"))
    for key in ("id", "scene", "move", "axis_side", "palette_token", "sound_line"):
        if not isinstance(card.get(key), str) or not card[key].strip():
            found.append(problem("card_field", f"{key} is a non-empty string", key))
    if not _lens_names(card):
        found.append(problem("card_field", "lens is a focal length in mm above 0, or a non-empty string", "lens"))
    if not _light_names(card):
        found.append(problem("card_field", "light_kit is a non-empty string, or an object naming its kit and its "
                                           "key light's source", "light_kit"))
    fps, duration = card.get("fps"), card.get("duration_frames")
    if not isinstance(fps, (int, float)) or isinstance(fps, bool) or fps <= 0:
        found.append(problem("card_field", "fps is a positive number", "fps"))
    if not isinstance(duration, int) or isinstance(duration, bool) or duration <= 0:
        found.append(problem("card_field", "duration_frames is a whole number above 0", "duration_frames"))
        duration = 0
    if card.get("kind") not in KINDS:
        found.append(problem("card_field", f"kind is one of {KINDS}", "kind"))
    carrier = card.get("carrier")
    if isinstance(carrier, str) and carrier.lower() in BANNED_CARRIERS:
        found.append(problem("card_carrier", f"the story is carried by picture or sound, never a {carrier}",
                             "carrier"))
    elif carrier not in CARRIERS:
        found.append(problem("card_field", f"carrier is one of {CARRIERS}", "carrier"))
    if card.get("route") not in ROUTES:
        found.append(problem("card_field", f"route is one of {ROUTES}", "route"))
    layers = card.get("depth_layers")
    if not (isinstance(layers, list) and len(layers) == 3 and all(isinstance(x, str) and x.strip() for x in layers)):
        found.append(problem("card_depth", "depth_layers names foreground, midground and background", "depth_layers"))
    texts = card.get("diegetic_text")
    if not isinstance(texts, list) or not all(isinstance(t, str) for t in texts):
        found.append(problem("card_field", "diegetic_text is a list of strings", "diegetic_text"))
    elif not _is_title(card):
        lit = _lit_props(props)
        found += [problem("card_diegetic", f"{t!r} is not a lit, in-perspective prop in props.json",
                          f"diegetic_text[{i}]") for i, t in enumerate(texts) if t.casefold() not in lit]
    found += _span_problems(card.get("holds"), duration) if duration else []
    found += _exempt_problems(card.get("exempt"))
    if "prompt" in card and not isinstance(card["prompt"], str):
        found.append(problem("card_field", "prompt is one string: one frame per call", "prompt"))
    return found


def budget(cards: Sequence[Mapping[str, Any]], max_s: float = NOT_SLIDE_DEFAULTS["title_credit_max_s"]
           ) -> list[Problem]:
    """Problems of a shot list's text budget: at most one title and one credit card, under ``max_s`` together."""
    found: list[Problem] = []
    for kind in ("title", "credit"):
        ids = [c.get("id") for c in cards if c.get("kind") == kind]
        if len(ids) > 1:
            found.append(problem("budget_count", f"at most one {kind} card (found {ids})", kind))
    seconds = sum(c["duration_frames"] / c["fps"] for c in cards if _is_title(c))
    if seconds >= max_s:
        found.append(problem("budget_time", f"title and credit run {seconds:.2f} s; keep them under {max_s:g} s",
                             "duration_frames"))
    return found


# -- lints -----------------------------------------------------------------------------------------------------------

def lint_prompt(card: Mapping[str, Any]) -> list[Problem]:
    """Problems of a card's image prompt: no layout words, no quoted text the card does not declare, and the lens,
    light kit and all three depth layers named, so the model is asked for a scene, one frame per call."""
    prompt = card.get("prompt")
    if _is_title(card) or not isinstance(prompt, str):
        return []
    found = [problem("prompt_word", f"{w!r} asks for a layout, not a scene", "prompt")
             for w in BANNED_PROMPT_WORDS if re.search(rf"\b{w}\b", prompt, re.I)]
    declared = {t.casefold() for t in card.get("diegetic_text") or []}
    for match in QUOTED.finditer(prompt):
        text = next(g for g in match.groups() if g)
        if text.casefold() not in declared:
            found.append(problem("prompt_quote", f"quoted {text!r} would be drawn as text; declare it as diegetic "
                                                 "text on a prop or remove it", "prompt"))
    if MULTI_FRAME.search(prompt):
        found.append(problem("prompt_frames", "one frame per call: ask for a single picture", "prompt"))
    for key, names in (("lens", _lens_names(card)), ("light_kit", _light_names(card))):
        if not any(re.search(pattern, prompt, re.I) for pattern in names):
            found.append(problem("prompt_missing", f"the prompt names the card's {key}", "prompt"))
    for layer in card.get("depth_layers") or []:
        if str(layer).casefold() not in prompt.casefold():
            found.append(problem("prompt_missing", f"the prompt names the depth layer {layer!r}", "prompt"))
    return found


class _DomLint(HTMLParser):
    """Walks a page and records what makes it read as a document or interface instead of a picture."""

    def __init__(self, diegetic: Iterable[str]) -> None:
        super().__init__(convert_charrefs=True)
        self.diegetic = {t.casefold() for t in diegetic}
        self.open: list[tuple[str, bool]] = []  # (tag, inside data-diegetic)
        self.found: list[Problem] = []

    def _where(self) -> str:
        return f"line {self.getpos()[0]}"

    def _diegetic(self) -> bool:
        return bool(self.open) and self.open[-1][1]

    def _not_rendered(self) -> bool:
        """True inside ``<title>`` or ``<template>``, whose content never reaches the frame."""
        return any(tag in NOT_RENDERED for tag, _ in self.open)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        diegetic = self._diegetic() or any(name == "data-diegetic" for name, _ in attrs)
        if not diegetic and not self._not_rendered():
            if tag in UI_ELEMENTS:
                self.found.append(problem("dom_element", f"<{tag}> is interface or document structure",
                                          self._where()))
            style = dict(attrs).get("style") or ""
            self.found += [problem("dom_style", f"{prop} draws a UI box", self._where())
                           for prop in _ui_styles(style)]
        if tag not in VOID_ELEMENTS:
            self.open.append((tag, diegetic))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in VOID_ELEMENTS:
            self.open.pop()

    def handle_endtag(self, tag: str) -> None:
        for k in range(len(self.open) - 1, -1, -1):
            if self.open[k][0] == tag:
                del self.open[k:]
                return

    def handle_data(self, data: str) -> None:
        if self._not_rendered():
            return
        inside = self.open[-1][0] if self.open else ""
        if inside == "script":
            self._canvas_text(data)
        elif inside == "style":
            self._stylesheet(data)
        elif data.strip() and not self._diegetic():
            self.found.append(problem("dom_text", f"page text {data.strip()[:40]!r} is laid over the picture",
                                      self._where()))

    def _stylesheet(self, css: str) -> None:
        """Rules drawing borders or shadows, unless their selector is a ``data-diegetic`` element."""
        for selector, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
            if "data-diegetic" not in selector:
                self.found += [problem("dom_style", f"{prop} in {selector.strip()[:40]!r} draws a UI box",
                                       self._where()) for prop in _ui_styles(body)]

    def _canvas_text(self, script: str) -> None:
        """Canvas text calls: allowed only when the card lists diegetic text, and then only for listed strings."""
        for call, _, literal in CANVAS_TEXT.findall(script):
            if not self.diegetic or (literal and literal.casefold() not in self.diegetic):
                self.found.append(problem("dom_canvas_text", f"{call} draws text the card does not list",
                                          self._where()))


def _ui_styles(css: str) -> list[str]:
    """The border and shadow properties in ``css`` that draw something (``none`` and ``0`` draw nothing)."""
    return [prop.lower() for prop, value in UI_STYLE.findall(css)
            if value.strip().lower() not in ("", "none", "0", "0px", "initial", "unset")]


def lint_dom(html: str, diegetic: Iterable[str] = ()) -> list[Problem]:
    """Problems of an HTML page rendered as a film frame: visible text, interface elements, borders and shadows,
    and canvas text, each allowed only inside an element marked ``data-diegetic``."""
    parser = _DomLint(diegetic)
    parser.feed(html)
    parser.close()
    return parser.found


def _filter_names(graph: str) -> list[str]:
    """The filter names of an FFmpeg filter graph (chains split by ``;``, filters by ``,``, link labels dropped)."""
    names = []
    for item in re.split(r"[;,]", graph):
        match = re.match(r"\s*(?:\[[^\]]*\]\s*)*([A-Za-z0-9_]+)", item)
        if match:
            names.append(match.group(1))
    return names


def _receipt_args(receipt: Mapping[str, Any]) -> list[str]:
    """An ``ffmpeg.run`` receipt's argument list, from ``params.args`` (the call body) or ``args``."""
    params = receipt.get("params")
    args = params.get("args", receipt.get("args")) if isinstance(params, Mapping) else receipt.get("args")
    return [a for a in args if isinstance(a, str)] if isinstance(args, list) else []


def lint_ffmpeg(receipts: Sequence[Mapping[str, Any]], card: Mapping[str, Any]) -> list[Problem]:
    """Problems of the FFmpeg calls that made a shot: no filter that burns in text, subtitles or a tiled board, or
    draws sound as a picture. Title and credit cards are exempt."""
    if _is_title(card):
        return []
    found: list[Problem] = []
    for i, receipt in enumerate(receipts):
        if receipt.get("op") != "ffmpeg.run":
            continue
        args = _receipt_args(receipt)
        for k, flag in enumerate(args[:-1]):
            base = flag[1:].split(":", 1)[0] if flag.startswith("-") else ""
            lavfi_input = base == "i" and args[max(0, k - 2):k] == ["-f", "lavfi"]
            if base in FILTER_FLAGS or lavfi_input:
                found += [problem("ffmpeg_filter", f"{name} draws text or a board over the picture",
                                  f"receipts[{i}]") for name in _filter_names(args[k + 1]) if name in BANNED_FILTERS]
    return found


# -- pixel checks ----------------------------------------------------------------------------------------------------

def _parse_tsv(tsv: str) -> list[dict[str, Any]]:
    """Tesseract TSV rows that hold a word: ``{text, conf, box:[left, top, width, height]}``."""
    lines = tsv.splitlines()
    if not lines:
        return []
    head = lines[0].split("\t")
    rows = []
    for line in lines[1:]:
        cells = dict(zip(head, line.split("\t")))
        text = cells.get("text", "").strip()
        if text and cells.get("conf") not in (None, "", "-1"):
            rows.append({"text": text, "conf": float(cells["conf"]),
                         "box": [int(cells[k]) for k in ("left", "top", "width", "height")]})
    return rows


def word_hits(rows: Iterable[Mapping[str, Any]], diegetic: Iterable[str], size: tuple[int, int],
              conf_floor: float = 80, min_len: int = 3, alpha_share: float = 0.8) -> list[dict[str, Any]]:
    """The OCR words that count as text on screen: confident, mostly letters, ``min_len`` letters or more, and not a
    word of the diegetic text. ``box`` is ``[x0, y0, x1, y1]`` as shares of the ``(width, height)`` frame."""
    allowed = set().union(*(_words(t) for t in diegetic)) if diegetic else set()
    w, h = size
    hits = []
    for row in rows:
        text = row["text"]
        letters = sum(ch.isalpha() for ch in text)
        if row["conf"] < conf_floor or letters < min_len or letters < alpha_share * len(text):
            continue
        if _words(text) <= allowed:
            continue
        left, top, bw, bh = row["box"]
        hits.append({"word": text, "conf": row["conf"],
                     "box": [left / w, top / h, (left + bw) / w, (top + bh) / h]})
    return hits


def ocr_hits(png: str | Path, diegetic: Iterable[str] = (), conf_floor: float = 80, min_len: int = 3,
             alpha_share: float = 0.8) -> list[dict[str, Any]] | None:
    """Words Tesseract reads in ``png`` (``--psm 11``: sparse text anywhere) that are off the diegetic list, or
    ``None`` when Tesseract is not installed."""
    program = media.tool("tesseract")
    if program is None:
        return None
    done = subprocess.run([program, str(png), "stdout", "--psm", "11", "tsv"], stdin=subprocess.DEVNULL,
                          capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise media.MediaError(f"tesseract failed on {png}: {done.stderr.strip()[-400:]}")
    with Image.open(png) as image:
        size = image.size
    return word_hits(_parse_tsv(done.stdout), diegetic, size, conf_floor, min_len, alpha_share)


def _flat_mask(img: np.ndarray, tol: int) -> np.ndarray:
    """Pixels whose four neighbours are each within ``tol`` levels on every channel: rendered flat colour.
    Film grain, paint texture and lighting falloff all break it."""
    flat = np.ones(img.shape[:2], dtype=bool)
    step_x = np.abs(np.diff(img, axis=1)).max(axis=2) <= tol
    step_y = np.abs(np.diff(img, axis=0)).max(axis=2) <= tol
    flat[:, :-1] &= step_x
    flat[:, 1:] &= step_x
    flat[:-1, :] &= step_y
    flat[1:, :] &= step_y
    return flat


def largest_rectangle(mask: np.ndarray) -> tuple[int, int, int, int, int]:
    """The largest axis-aligned all-true rectangle in a boolean mask, by row histograms (each row's column heights,
    then the largest rectangle under that histogram with a stack): ``(area, x0, y0, x1, y1)``, ends exclusive."""
    rows, cols = mask.shape
    heights = np.zeros(cols, dtype=np.int64)
    best = (0, 0, 0, 0, 0)
    for y in range(rows):
        heights = np.where(mask[y], heights + 1, 0)
        stack: list[int] = []
        for x in range(cols + 1):
            h = int(heights[x]) if x < cols else 0
            while stack and heights[stack[-1]] >= h:
                top_h = int(heights[stack.pop()])
                left = stack[-1] + 1 if stack else 0
                if top_h * (x - left) > best[0]:
                    best = (top_h * (x - left), left, y + 1 - top_h, x, y + 1)
            stack.append(x)
    return best


def rectangle_hits(rgb: np.ndarray, min_area: float = 0.10, max_std: float = 2.0, min_luma: float = 20, *,
                   width: int = 320, tol: int = 3, colours: int = 6) -> list[dict[str, Any]]:
    """Large flat single-colour rectangles in an RGB frame: a slide's background, a card or a panel.

    The frame is scaled to ``width`` by nearest neighbour, so grain and texture survive the scaling. For each of the
    ``colours`` most common flat colours, the largest rectangle of flat pixels within ``tol`` of that colour is a hit
    when it covers ``min_area`` of the frame, its standard deviation is at most ``max_std`` and its mean luma at least
    ``min_luma``. A smooth gradient sky changes colour across its height, so it never makes one large rectangle."""
    image = Image.fromarray(np.asarray(rgb, dtype=np.uint8)).convert("RGB")
    height = max(1, round(image.height * width / image.width))
    img = np.asarray(image.resize((width, height), Image.NEAREST), dtype=np.int16)
    flat = _flat_mask(img, tol)
    total = width * height
    bins = (img[..., 0] >> 3) * 1024 + (img[..., 1] >> 3) * 32 + (img[..., 2] >> 3)
    values, counts = np.unique(bins[flat], return_counts=True)
    hits = []
    for value in values[np.argsort(counts)[::-1][:colours]]:
        if counts[values == value][0] < min_area * total:
            continue
        centre = np.median(img[flat & (bins == value)], axis=0)
        mask = flat & (np.abs(img - centre).max(axis=2) <= tol)
        area, x0, y0, x1, y1 = largest_rectangle(mask)
        if area < min_area * total:
            continue
        inside = img[y0:y1, x0:x1].reshape(-1, 3).astype(np.float64)
        std = float(inside.std(axis=0).max())
        luma = float(inside.mean(axis=0) @ np.array([0.2126, 0.7152, 0.0722]))
        if std <= max_std and luma >= min_luma:
            hits.append({"box": [x0 / width, y0 / height, x1 / width, y1 / height], "area": round(area / total, 4),
                         "colour": [int(round(c)) for c in centre], "std": round(std, 3)})
    return hits


def depth_bands(depth: np.ndarray, *, bins: int = 10, share: float = 0.03, min_range: float = 0.02) -> int:
    """How many depth layers a 16-bit depth map holds: histogram bins over its own range that hold ``share`` of the
    pixels. A map whose range is under ``min_range`` of full scale is one plane."""
    values = np.asarray(depth, dtype=np.float64).ravel()
    lo, hi = float(values.min()), float(values.max())
    if hi - lo < min_range * 65535:
        return 1
    counts, _ = np.histogram(values, bins=bins, range=(lo, hi))
    return int((counts >= share * values.size).sum())


def depth_hits(depth_u16: np.ndarray, min_bands: int = 3, **bands: Any) -> list[dict[str, Any]]:
    """One hit when the depth map has fewer than ``min_bands`` layers: a card on a wall, not a scene."""
    found = depth_bands(depth_u16, **bands)
    return [{"bands": found, "min_bands": min_bands}] if found < min_bands else []


def holds_s(holds: Iterable[Sequence[int]], fps: float) -> list[tuple[float, float]]:
    """Declared holds ``[f0, f1]`` (inclusive frames) as seconds ``(start, end)``."""
    return [(f0 / fps, (f1 + 1) / fps) for f0, f1 in holds]


def static_spans(freezes: Iterable[Mapping[str, float]], fps: float, holds: Iterable[Sequence[int]],
                 min_frames: int = 24) -> list[dict[str, float]]:
    """The parts of freezedetect's ``[{start, end}]`` spans outside every hold that last ``min_frames`` or more."""
    held = holds_s(holds, fps)
    found = []
    for span in freezes:
        pieces = [(span["start"], span["end"])]
        for h0, h1 in held:
            pieces = [p for a, b in pieces for p in ((a, min(b, h0)), (max(a, h1), b)) if p[1] > p[0]]
        found += [{"t0": a, "t1": b} for a, b in pieces if (b - a) * fps >= min_frames - 0.5]
    return found


def static_hits(video: str | Path, fps: float, holds: Iterable[Sequence[int]], min_frames: int = 24,
                noise_db: float = -60.0) -> list[dict[str, float]] | None:
    """Runs of ``min_frames`` or more still frames outside the card's holds, read from every frame by freezedetect,
    or ``None`` without ffmpeg."""
    freezes = media.freezedetect(video, noise_db=noise_db, min_s=min_frames / fps)
    return None if freezes is None else static_spans(freezes, fps, holds, min_frames)


def apply_exemptions(hits: Mapping[str, Sequence[Mapping[str, Any]]], exempt: Iterable[Mapping[str, Any]]
                     ) -> tuple[dict[str, list[dict[str, Any]]], list[dict[str, Any]]]:
    """Split pixel hits into those kept and those a card exemption covers. An exemption names a check and may name a
    region; a hit is covered when its box's centre lies inside that region (or always, without one)."""
    rules = list(exempt)
    kept: dict[str, list[dict[str, Any]]] = {}
    exempted: list[dict[str, Any]] = []
    for name, rows in hits.items():
        kept[name] = []
        for hit in rows:
            rule = next((r for r in rules if r.get("check") == name and _covers(r.get("region"), hit.get("box"))),
                        None)
            if rule is None:
                kept[name].append(dict(hit))
            else:
                exempted.append({"check": name, "hit": dict(hit), "reason": rule["reason"]})
    return kept, exempted


def _covers(region: Sequence[float] | None, box: Sequence[float] | None) -> bool:
    """True when an exemption region covers a hit: no region covers all, else the box centre must be inside."""
    if region is None:
        return True
    if box is None:
        return False
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    return region[0] <= cx <= region[2] and region[1] <= cy <= region[3]


# -- the report ------------------------------------------------------------------------------------------------------

def _resolve(base: Path, value: Any) -> Path:
    """A spec path, read relative to the folder the spec is in."""
    if not isinstance(value, str) or not value:
        raise NotSlideError(f"expected a file path, got {value!r}")
    path = base / value
    if not path.is_file():
        raise NotSlideError(f"{value} is not a file")
    return path


def _document(base: Path, value: Any, name: str, inputs: dict[str, str]) -> Any:
    """A JSON input given inline or as a path; its digest is recorded in ``inputs`` under its path or ``name``."""
    if isinstance(value, Mapping):
        inputs[name] = digest(value)
        return value
    path = _resolve(base, value)
    inputs[value] = sha256_file(path)
    return json.loads(path.read_text())


def _files(base: Path, values: Any, inputs: dict[str, str]) -> list[Path]:
    """A list of spec paths, each recorded in ``inputs``."""
    if values is None:
        return []
    if not isinstance(values, list):
        raise NotSlideError(f"expected a list of file paths, got {values!r}")
    paths = [_resolve(base, v) for v in values]
    inputs.update({v: sha256_file(p) for v, p in zip(values, paths)})
    return paths


def _frames(boards: Sequence[Path], video: Path | None, card: Mapping[str, Any], scratch: Path, width: int
            ) -> tuple[list[tuple[str, float, Path]], bool]:
    """Every picture to read as ``(name, time_s, png)``: each board, then the shot sampled at about 1 fps, and
    whether the shot was read. Without ffmpeg the boards are still returned, with ``False``."""
    frames = [(p.name, 0.0, p) for p in boards]
    if video is None:
        return frames, True
    duration = card["duration_frames"] / card["fps"]
    count = max(1, int(duration))
    times = [(k + 0.5) * duration / count for k in range(count)]
    pictures = media.read_frames(video, times, width)
    if pictures is None:
        return frames, False
    for t, rgb in zip(times, pictures):
        png = scratch / f"shot_{t:08.3f}.png"
        Image.fromarray(rgb).save(png)
        frames.append((f"{video.name}@{t:.3f}", t, png))
    return frames, True


def _pixels(path: Path, mode: str | None = None) -> np.ndarray:
    """A picture file as an array (in ``mode`` when given), with the file closed straight after reading."""
    with Image.open(path) as image:
        return np.asarray(image.convert(mode) if mode else image)


def _depth_map(path: Path) -> np.ndarray:
    """A depth map as ``uint16``. Anything but a 16-bit single-channel map is refused: an 8-bit or colour map never
    reaches the depth range floor, so it would always read as one flat plane."""
    arr = _pixels(path)
    if arr.ndim == 2 and arr.dtype.kind == "u" and arr.dtype.itemsize == 2:
        return arr.astype(np.uint16)
    if arr.ndim == 2 and arr.dtype == np.int32 and arr.size and arr.min() >= 0 and arr.max() <= 65535:
        return arr.astype(np.uint16)  # Pillow reads some 16-bit maps as mode "I"
    raise NotSlideError(f"{path.name} must be a 16-bit single-channel depth map")


def _where(rows: Iterable[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """A check's ``where``: one ``{t0, t1, frame}`` per distinct frame with a hit."""
    seen: dict[str, dict[str, Any]] = {}
    for r in rows:
        t0, t1 = r.get("t0", r.get("t", 0.0)), r.get("t1", r.get("t", 0.0))
        seen.setdefault(r.get("frame", ""), {"t0": t0, "t1": t1, "frame": r.get("frame", "")})
    return list(seen.values())


def _pixel_readings(spec: Mapping[str, Any], base: Path, card: Mapping[str, Any], limits: Mapping[str, Any],
                    inputs: dict[str, str]) -> dict[str, list[dict[str, Any]] | str]:
    """Each pixel check's hits on every frame, or its not_applicable / not_measured reason as a string."""
    if _is_title(card):
        return {name: f"not_applicable: {NA_TITLE}" for name in PIXEL_CHECKS}
    boards = _files(base, spec.get("boards"), inputs)
    video = _files(base, [spec["video"]], inputs)[0] if spec.get("video") else None
    depth = _files(base, spec.get("depth"), inputs)
    diegetic = card.get("diegetic_text") or []
    unread = "not_measured: ffmpeg is not installed, so the shot's frames were not read"
    found: dict[str, list[dict[str, Any]] | str] = {}
    with tempfile.TemporaryDirectory() as scratch:
        frames, shot_read = _frames(boards, video, card, Path(scratch), int(limits["ocr_width_px"]))
        if frames:
            found["ocr"] = _ocr_all(frames, diegetic, limits)
            found["rectangle"] = _rectangles_all(frames, limits)
        else:
            found["ocr"] = found["rectangle"] = f"not_applicable: {NA_NO_PICTURE}"
    if not shot_read:  # a hit on a board stands; a clean board does not clear a shot nobody looked at
        found.update({name: unread for name in ("ocr", "rectangle")
                      if found[name] in ([], f"not_applicable: {NA_NO_PICTURE}")})
    found["depth"] = _depth_all(depth, limits)
    if video is None:
        found["static"] = f"not_applicable: {NA_NO_VIDEO}"
    else:
        spans = static_hits(video, card["fps"], card.get("holds") or [], int(limits["static_frames"]),
                            limits["freeze_noise_db"])
        found["static"] = unread if spans is None else [{"frame": video.name, **s} for s in spans]
    return found


def _ocr_all(frames: Sequence[tuple[str, float, Path]], diegetic: Sequence[str], limits: Mapping[str, Any]
             ) -> list[dict[str, Any]] | str:
    """OCR hits over every frame, or the not_measured reason without Tesseract."""
    hits: list[dict[str, Any]] = []
    for name, t, png in frames:
        found = ocr_hits(png, diegetic, limits["ocr_conf_floor"], int(limits["ocr_min_len"]),
                         limits["ocr_alpha_share"])
        if found is None:
            return "not_measured: tesseract is not installed"
        hits += [{"frame": name, "t": t, **hit} for hit in found]
    return hits


def _rectangles_all(frames: Sequence[tuple[str, float, Path]], limits: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Flat single-colour rectangle hits over every frame."""
    hits: list[dict[str, Any]] = []
    for name, t, png in frames:
        found = rectangle_hits(_pixels(png, "RGB"), limits["rect_min_area"], limits["rect_max_std"],
                               limits["rect_min_luma"], width=int(limits["rect_width_px"]),
                               tol=int(limits["rect_flat_tol"]), colours=int(limits["rect_colours"]))
        hits += [{"frame": name, "t": t, **hit} for hit in found]
    return hits


def _depth_all(depth: Sequence[Path], limits: Mapping[str, Any]) -> list[dict[str, Any]] | str:
    """Flat-depth hits over every depth map, or the not_applicable reason without depth maps."""
    if not depth:
        return f"not_applicable: {NA_NO_DEPTH}"
    hits: list[dict[str, Any]] = []
    for path in depth:
        found = depth_hits(_depth_map(path), int(limits["depth_min_bands"]), bins=int(limits["depth_bins"]),
                           share=limits["depth_band_share"], min_range=limits["depth_min_range"])
        hits += [{"frame": path.name, "t": 0.0, **hit} for hit in found]
    return hits


def _shot_list(spec: Mapping[str, Any], base: Path, inputs: dict[str, str]) -> list[Mapping[str, Any]]:
    """The spec's ``cards`` (each inline or a ``shots/<id>.json`` path, recorded in ``inputs``), ``[]`` when not
    given. The text budget reads each card's length, so each needs a number ``fps`` and a whole ``duration_frames``."""
    values = spec.get("cards")
    if values is None:
        return []
    if not isinstance(values, list):
        raise NotSlideError("cards is a list of shot cards or their paths")
    cards = [_document(base, value, f"cards[{i}]", inputs) for i, value in enumerate(values)]
    for i, card in enumerate(cards):
        if not isinstance(card, Mapping) or not _is_timed(card):
            raise NotSlideError(f"cards[{i}] is a shot card with a positive fps and a whole duration_frames")
    return cards


def _receipts(spec: Mapping[str, Any], inputs: dict[str, str]) -> list[Mapping[str, Any]]:
    """The spec's ``receipts`` (``[]`` when not given), with their digest recorded in ``inputs``."""
    receipts = spec.get("receipts")
    if receipts is None:
        return []
    if not isinstance(receipts, list) or not all(isinstance(r, Mapping) for r in receipts):
        raise NotSlideError("receipts is a list of receipt objects")
    inputs["receipts"] = digest(receipts)
    return receipts


def _lint_rows(spec: Mapping[str, Any], base: Path, card: Mapping[str, Any], props: Mapping[str, Any] | None,
               limits: Mapping[str, Any], inputs: dict[str, str]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """The lint checks (blockers) and their problems by lint. Without a shot list the budget is read on the card
    alone, so a lone title or credit card still has a length limit."""
    diegetic = card.get("diegetic_text") or []
    html = [p.read_text() for p in _files(base, spec.get("html"), inputs)]
    receipts = _receipts(spec, inputs)
    cards = _shot_list(spec, base, inputs) or [card]
    found: dict[str, list[Problem] | str] = {"card": validate_card(card, props)}
    found["budget"] = budget(cards, limits["title_credit_max_s"]) if all(map(_is_timed, cards)) else NA_UNTIMED
    if _is_title(card):
        found.update(prompt=NA_TITLE, dom=NA_TITLE, ffmpeg=NA_TITLE)
    else:
        found["prompt"] = lint_prompt(card) if isinstance(card.get("prompt"), str) else NA_NO_PROMPT
        found["dom"] = [p for page in html for p in lint_dom(page, diegetic)] if html else NA_NO_HTML
        found["ffmpeg"] = lint_ffmpeg(receipts, card) if receipts else NA_NO_RECEIPTS
    rows = []
    for name in LINTS:
        value = found[name]
        if isinstance(value, str):
            rows.append(check_row(f"lint.{name}", "blocker", "not_applicable", None, 0, tool="python",
                                  reason=value))
        else:
            rows.append(check_row(f"lint.{name}", "blocker", "fail" if value else "pass", len(value), 0,
                                  tool="python"))
    return rows, {name: value for name, value in found.items() if not isinstance(value, str)}


def _pixel_row(name: str, value: list[dict[str, Any]] | str) -> dict[str, Any]:
    """One pixel check as a warning row: it fails on a hit, but only ``decide`` turns hits into a verdict."""
    tool = PIXEL_TOOLS[name]
    if isinstance(value, str):
        status, reason = value.split(": ", 1)
        if status == "not_measured":
            return not_measured(f"pixel.{name}", "warning", 0, tool=tool, reason=reason)
        return check_row(f"pixel.{name}", "warning", "not_applicable", None, 0, tool=tool, reason=reason)
    return check_row(f"pixel.{name}", "warning", "fail" if value else "pass", len(value), 0, tool=tool,
                     where=_where(value))


def _pixel_hits(checks: Iterable[Mapping[str, Any]]) -> int:
    """How many distinct pixel checks hit, read from the check rows: failed ``pixel.*`` rows that were measured.
    ``decide`` and ``calibrate`` count from the rows, never from a ``checks_hit`` a report hands in."""
    return sum(1 for c in checks if str(c.get("id", "")).startswith("pixel.") and c.get("status") == "fail"
               and c.get("value") != NOT_MEASURED)


def _unmeasured(checks: Iterable[Mapping[str, Any]]) -> list[str]:
    """The ids of the pixel checks whose tool was missing."""
    return [c["id"] for c in checks if str(c.get("id", "")).startswith("pixel.") and c.get("value") == NOT_MEASURED]


def _report_checks(report: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    """A report's check rows, refused when missing: a report without checks must never read as a pass."""
    checks = report.get("checks")
    if not isinstance(checks, list) or not checks or not all(isinstance(c, Mapping) for c in checks):
        raise ValueError("the report carries its check rows")
    return checks


def _thresholds(spec: Mapping[str, Any]) -> dict[str, Any]:
    """The defaults with the spec's overrides; an unknown threshold name is refused rather than ignored."""
    given = spec.get("thresholds") or {}
    unknown = sorted(set(given) - set(NOT_SLIDE_DEFAULTS))
    if unknown:
        raise NotSlideError(f"unknown thresholds {unknown}; known: {sorted(NOT_SLIDE_DEFAULTS)}")
    return {**NOT_SLIDE_DEFAULTS, **given}


def check_shot(spec: Mapping[str, Any], base: Path = Path(".")) -> dict[str, Any]:
    """The not-slide report for one shot or board (``studio.not_slide_in.v1``, paths read from ``base``).

    The spec is ``{schema, card, props?, cards?, boards?:[png], video?, depth?:[png16], html?:[path], receipts?,
    evidence?, thresholds?}``. Lints are blockers, so a lint problem fails the report on its own; pixel checks are
    warnings counted in ``checks_hit`` for ``decide``."""
    if not isinstance(spec, Mapping) or spec.get("schema") != IN_SCHEMA:
        raise NotSlideError(f"the spec is a {IN_SCHEMA} object")
    if "card" not in spec:
        raise NotSlideError("the spec names the shot card")
    limits = _thresholds(spec)
    inputs: dict[str, str] = {}
    card = _document(base, spec["card"], "card", inputs)
    if not isinstance(card, Mapping):
        raise NotSlideError("the shot card is a studio.shot.v1 object")
    props = _document(base, spec["props"], "props", inputs) if spec.get("props") else None
    lint_rows, lint = _lint_rows(spec, base, card, props, limits, inputs)
    readings: dict[str, list[dict[str, Any]] | str] = (
        {name: f"not_applicable: {NA_BAD_CARD}" for name in PIXEL_CHECKS} if lint.get("card")
        else _pixel_readings(spec, base, card, limits, inputs))
    measured = {name: v for name, v in readings.items() if not isinstance(v, str)}
    kept, exempted = apply_exemptions(measured, card.get("exempt") or [])
    readings = {**readings, **kept}
    checks = lint_rows + [_pixel_row(name, readings[name]) for name in PIXEL_CHECKS]
    raised = [{"id": f"pixel.{name}"} for name in PIXEL_CHECKS if kept.get(name)]
    raised += [{"id": f"pixel.{e['check']}", "exempted_by": e["reason"]} for e in exempted]
    evidence = _document(base, spec["evidence"], "evidence", inputs) if spec.get("evidence") else None
    report = make_report("not_slide", inputs=inputs, thresholds=limits, checks=checks, warnings_raised=raised)
    report.update(pixel=readings, exempted=exempted, checks_hit=_pixel_hits(checks), lint=lint)
    if isinstance(evidence, Mapping):  # media.evidence texture readings, kept beside the hits for calibration
        report["frame_texture"] = evidence.get("frame_texture", [])
    return report


# -- the decision ----------------------------------------------------------------------------------------------------

def decide(report: Mapping[str, Any], slide_votes: int, of: int = 3) -> dict[str, str]:
    """The not-slide verdict from a report and the number of the ``of`` voters who called the frame a slide.

    Lint failures and pixel hits are recounted from the report's check rows, so a report whose ``blockers_failed``
    or ``checks_hit`` was edited cannot pass. In order: a lint problem fails without reading a vote; a majority of
    slide votes fails; one vote short of a majority fails with two distinct pixel checks hit and escalates with one;
    an unmeasured pixel check (OCR without Tesseract, or the still-frame check without ffmpeg) escalates;
    two checks hit with no vote escalate, never a silent pass; anything else passes."""
    if not 0 <= slide_votes <= of:
        raise ValueError(f"slide_votes is between 0 and {of}")
    checks = _report_checks(report)
    failed = blockers_failed(checks)
    if failed:
        return {"verdict": "fail", "reason": f"lint problems: {', '.join(failed)}"}
    hit = _pixel_hits(checks)
    unmeasured = _unmeasured(checks)
    if slide_votes >= of // 2 + 1:
        return {"verdict": "fail", "reason": f"{slide_votes} of {of} voters saw a slide"}
    if slide_votes and hit >= 2:
        return {"verdict": "fail", "reason": f"a slide vote and {hit} pixel checks hit"}
    if slide_votes and hit == 1:
        return {"verdict": "escalate", "reason": "a slide vote and one pixel check hit"}
    if unmeasured:
        return {"verdict": "escalate", "reason": f"not measured: {', '.join(unmeasured)}"}
    if hit >= 2:
        return {"verdict": "escalate", "reason": f"{hit} pixel checks hit with no slide vote"}
    return {"verdict": "pass", "reason": "no lint problem, no slide majority, pixel checks short of the rule"}


def calibrate(pack: Mapping[str, Any], reports: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """Whether one threshold set separates a ``studio.calibration.v1`` pack's not-slide items.

    Accepted only with zero false fails (no ``hard_negative`` or ``scene_good`` item with a lint problem or two or
    more checks hit, the line one stray vote would turn into a fail) and every ``slide_positive`` caught (a lint
    problem, or two or more checks hit, so the pixels alone never let it pass silently). Every report must use the
    same thresholds and have every pixel check measured: thresholds are never approved on readings nobody took."""
    items = [i for i in pack.get("items") or [] if i.get("kind") in ("slide_positive", "scene_good", "hard_negative")]
    missing = [i["id"] for i in items if i["id"] not in reports]
    if missing:
        raise ValueError(f"no report for calibration items {missing}")
    digests = {reports[i["id"]].get("thresholds_sha256") for i in items}
    if len(digests) > 1:
        raise ValueError("the reports were made with different thresholds; calibrate one set at a time")
    checks = {i["id"]: _report_checks(reports[i["id"]]) for i in items}
    unread = {k: _unmeasured(rows) for k, rows in checks.items() if _unmeasured(rows)}
    if unread:
        raise ValueError(f"calibration needs every pixel check measured; not measured: {unread}")
    per_item = {i["id"]: {"kind": i["kind"], "checks_hit": _pixel_hits(checks[i["id"]]),
                          "lint_failed": bool(blockers_failed(checks[i["id"]]))} for i in items}
    false_fails = [k for k, v in per_item.items() if v["kind"] != "slide_positive"
                   and (v["lint_failed"] or v["checks_hit"] >= 2)]
    missed = [k for k, v in per_item.items() if v["kind"] == "slide_positive"
              and not v["lint_failed"] and v["checks_hit"] < 2]
    return {"accepted": bool(items) and not false_fails and not missed, "thresholds_sha256": digests.pop() if digests
            else None, "false_fails": false_fails, "missed": missed, "per_item": per_item}


# -- the command -----------------------------------------------------------------------------------------------------

def main(argv: Sequence[str]) -> int:
    """``not-slide <spec.json>``: write ``out/report.json``. Returns 0 when written (the verdict is in the report),
    1 when the spec or an input is refused (the reason on stderr), 2 for a wrong command line."""
    if list(argv[:1]) in (["-h"], ["--help"]):
        print(USAGE)
        return 0
    if len(argv) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    spec_path = Path(argv[0])
    try:
        report = check_shot(json.loads(spec_path.read_text()), spec_path.parent)
    except (OSError, ValueError, media.MediaError) as refused:
        print(f"not-slide: {refused}", file=sys.stderr)
        return 1
    out = Path("out")
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, indent=1))
    print(f"not-slide: {report['verdict']}, lint {report['blockers_failed'] or 'clean'}, "
          f"pixel checks hit {report['checks_hit']}")
    return 0

