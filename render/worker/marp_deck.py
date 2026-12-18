"""``slides.marp``: a Markdown deck written as Marp slides (Marp CLI, MIT) and printed by the image's Chrome to a PDF,
a .pptx of slide pictures, a standalone HTML deck or one PNG a slide.

A slide ends at a line that is ``---`` alone, outside the front matter and outside fenced code: the slides counted
from the Markdown must equal the pages written, or the call fails. Emoji stay text (no Twemoji pictures, which come
from a CDN the worker cannot reach); pictures and fonts are the call's own files, read with ``--allow-local-files``.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import zipfile
import zlib
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
FORMATS = {"pdf": ["--pdf"], "pptx": ["--pptx"], "html": ["--html=false"], "png": ["--images", "png"]}
SLIDES_MAX = 200


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The deck gave no result worth using."""


def count_slides(markdown: str) -> int:
    """Marp's slide count: one more than the ``---`` rulers outside the front matter and fenced code."""
    lines = markdown.splitlines()
    start = 0
    if lines and lines[0].strip() == "---":
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
        start = end + 1 if end is not None else 0
    fence, rulers = None, 0
    for line in lines[start:]:
        mark = re.match(r"^\s*(```+|~~~+)", line)
        if mark:
            fence = None if fence and mark.group(1)[0] == fence[0] and len(mark.group(1)) >= len(fence) else (fence or mark.group(1))
            continue
        if fence is None and line.rstrip() == "---":
            rulers += 1
    return rulers + 1


PAGE = re.compile(rb"/Type\s*/Page(?![a-z])")
STREAM = re.compile(rb"(?<!end)stream\r?\n(.*?)\r?\nendstream", re.S)


def pdf_pages(path: Path) -> int:
    """Page objects in the file, including those Chrome packs into compressed object streams."""
    data = path.read_bytes()
    pages = len(PAGE.findall(data))
    for body in STREAM.findall(data):
        try:
            pages += len(PAGE.findall(zlib.decompress(body)))
        except zlib.error:
            continue
    return pages


def pptx_slides(path: Path) -> int:
    with zipfile.ZipFile(path) as z:
        return sum(1 for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n))


def html_slides(path: Path) -> int:
    return len(re.findall(r"<section\b", path.read_text(errors="replace")))


def render(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    unknown = set(params) - {"deck", "images", "format"}
    if unknown:
        raise Refusal(f"slides.marp takes deck, images and format, not {sorted(unknown)}")
    marp, chrome = tools.get("marp"), os.environ.get("CHROME")
    if not marp or not Path(marp).exists() or not chrome:
        raise Absent("this image carries no Marp CLI and Chrome")
    deck = Path(params["deck"])
    fmt = params.get("format", "pdf")
    if fmt not in FORMATS:
        raise Refusal(f"params.format is one of {sorted(FORMATS)}")
    want = count_slides(deck.read_text(errors="replace"))
    if want > SLIDES_MAX:
        raise Refusal(f"the deck has {want} slides; at most {SLIDES_MAX}")
    OUT.mkdir(exist_ok=True)
    config = OUT / ".marp-config.json"
    config.write_text(json.dumps({"options": {"emoji": {"shortcode": True, "unicode": False}}}))
    target = OUT / ("slides/slide.png" if fmt == "png" else f"deck.{fmt}")
    target.parent.mkdir(parents=True, exist_ok=True)
    cmd = [marp, "--no-stdin", "--allow-local-files", "--browser-path", chrome, "--config-file", str(config),
           *FORMATS[fmt], str(deck), "-o", str(target)]
    done = subprocess.run(cmd, capture_output=True, text=True, timeout=540,
                          env={**os.environ, "CHROME_PATH": chrome, "CHROME_NO_SANDBOX": "1",
                               "PUPPETEER_SKIP_DOWNLOAD": "1"})
    config.unlink()
    if done.returncode != 0:
        raise Failure(f"marp exited {done.returncode}: {(done.stderr or done.stdout).strip()[-400:]}")
    if fmt == "png":
        pictures = sorted(p.name for p in target.parent.glob("slide.*.png"))
        got = len(pictures)
    elif not target.is_file():
        raise Failure(f"marp wrote no {target}")
    else:
        got = {"pdf": pdf_pages, "pptx": pptx_slides, "html": html_slides}[fmt](target)
    if got != want:
        raise Failure(f"the Markdown has {want} slides but marp wrote {got}")
    report = {"format": fmt, "slides": want, "written": got,
              "files": pictures if fmt == "png" else [target.name], "marp": done.stderr.strip().splitlines()[-1:]}
    (OUT / "deck.json").write_text(json.dumps(report, indent=1))
    return {"slides": want}
