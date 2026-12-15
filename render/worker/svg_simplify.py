"""``svg.simplify``: a messy SVG rewritten as plain filled paths with picosvg (Google Fonts, Apache-2.0).

picosvg turns strokes into outlines, applies clip paths and transforms, resolves ``use`` and nested ``svg``, ungroups,
and drops what paints nothing, so the drawing becomes ``path`` elements with a fill and nothing else: the form a Lottie
shape layer, a font's colour glyph, a plotter or a path tween reads without surprises. Gradients stay (as
``linearGradient`` or ``radialGradient`` in ``defs``). The call is then measured: resvg draws the source and the result at
the same size and the share of pixels that changed by more than ``CHANGED_LEVEL`` must stay under ``CHANGED_MAX``, or
the result is refused as not the same drawing.

Runs in the image's graphics Python (picosvg, skia-pathops, lxml, absl-py, numpy, Pillow).
"""

from __future__ import annotations

import json
import subprocess
import tempfile
import xml.etree.ElementTree as ElementTree
from collections import Counter
from pathlib import Path
from typing import Any, Mapping

#: A pixel counts as changed when one of its channels (alpha included) moves by more than this many levels.
CHANGED_LEVEL = 64
#: The share of pixels that may change: stroke outlines and clip edges are anti-aliased a little differently.
CHANGED_MAX = 0.01
#: The longer side resvg draws both pictures at for the check.
CHECK_SIDE = 512
#: Elements picosvg may leave in a result (``SVG.checkpicosvg``): everything else is gone.
KEPT = {"svg", "defs", "path", "linearGradient", "radialGradient", "stop"}


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """The call cannot be run as asked."""


class Failure(Exception):
    """An input gave no answer worth using."""


def _only(params: Mapping[str, Any], allowed: set[str]) -> None:
    unknown = set(params) - allowed
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")


def tags(text: str) -> Counter:
    """``{element name: count}`` of an SVG's text, without namespaces."""
    root = ElementTree.fromstring(text.encode())
    return Counter(e.tag.rsplit("}", 1)[-1] for e in root.iter() if isinstance(e.tag, str))


def drawn(svg: Path, resvg: str, side: int) -> Any:
    """``svg`` drawn by resvg with its longer side ``side`` px, as an RGBA array."""
    import numpy as np
    from PIL import Image
    with tempfile.TemporaryDirectory() as tmp:
        png = Path(tmp) / "drawn.png"
        done = subprocess.run([resvg, "--resources-dir", str(svg.parent), "-w", str(side), str(svg), str(png)],
                              capture_output=True, text=True, timeout=120)
        if done.returncode != 0:
            raise Failure(f"resvg could not draw {svg.name}: {done.stderr.strip()[:300]}")
        return np.asarray(Image.open(png).convert("RGBA"), dtype=np.int16)


def compare(before: Any, after: Any) -> dict[str, Any]:
    """The changed share between two drawings of the same size (``CHANGED_LEVEL``), and the largest change."""
    import numpy as np
    if before.shape != after.shape:
        return {"same_size": False, "changed_share": 1.0, "max_change": 255}
    change = np.abs(before - after).max(axis=2)
    return {"same_size": True, "changed_share": round(float((change > CHANGED_LEVEL).mean()), 5),
            "max_change": int(change.max())}


def simplify(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/simple.svg`` and ``out/simple.json`` from ``params.svg``."""
    _only(params, {"svg", "ndigits", "drop_unsupported"})
    source = Path(str(params.get("svg") or ""))
    if source.suffix.lower() != ".svg" or not source.is_file():
        raise Refusal("params.svg names an .svg file among the call's inputs")
    ndigits = int(params.get("ndigits", 3))
    drop = bool(params.get("drop_unsupported", False))
    try:
        from picosvg.svg import SVG
    except ImportError:
        raise Absent("this image lacks picosvg") from None
    text = source.read_text(encoding="utf-8")
    try:
        before = tags(text)
    except ElementTree.ParseError as error:
        raise Refusal(f"{source.name} is not well-formed XML: {error}"[:400]) from None
    try:
        result = SVG.parse(str(source)).topicosvg(ndigits=ndigits, drop_unsupported=drop)
    except ValueError as error:   # picosvg lists what it cannot rewrite (text, masks, filters, patterns...)
        hint = "" if drop else "; drop_unsupported true leaves those parts out"
        raise Refusal(f"picosvg cannot rewrite {source.name}: {str(error).strip()[:300]}{hint}") from None
    out = Path("out")
    out.mkdir(exist_ok=True)
    simple = out / "simple.svg"
    simple.write_text(result.tostring(pretty_print=True), encoding="utf-8")
    after = tags(simple.read_text(encoding="utf-8"))
    left = sorted(set(after) - KEPT)
    if left:
        raise Failure(f"picosvg left {', '.join(left)} in the result")
    report: dict[str, Any] = {"source": source.name, "ndigits": ndigits, "drop_unsupported": drop,
                              "elements_before": dict(sorted(before.items())), "elements_after": dict(sorted(after.items())),
                              "paths": after.get("path", 0), "bytes_before": len(text.encode()),
                              "bytes_after": simple.stat().st_size}
    resvg = tools.get("resvg")
    if resvg:
        check = compare(drawn(source, resvg, CHECK_SIDE), drawn(simple, resvg, CHECK_SIDE))
        report["check"] = {"side": CHECK_SIDE, "changed_level": CHANGED_LEVEL, "changed_max": CHANGED_MAX, **check}
        if not drop and (not check["same_size"] or check["changed_share"] > CHANGED_MAX):
            raise Failure(f"the simplified drawing differs from {source.name} on {check['changed_share']:.1%} of its "
                          f"pixels (at most {CHANGED_MAX:.0%}): not the same drawing")
    (out / "simple.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    return {"paths": report["paths"], **({"changed_share": report["check"]["changed_share"]} if "check" in report else {})}
