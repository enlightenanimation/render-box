"""``measure.tokens``: whether a page's styles keep to its design tokens. The check reads the CSS as written (style
sheets, a page's style blocks and style attributes): every colour, every font size in px and every margin, padding
and gap in px must be one of the tokens, or come through ``var()``; and each text and background pair the tokens name
must reach its contrast ratio. It reads source, not the computed page: rem, em, calc and named colours are counted
as unread, not judged. Standard library only."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
STYLES_MAX = 32
LISTED = 200
DECLARATION = re.compile(r"(--[\w-]+|[a-zA-Z-]+)\s*:\s*([^;{}]+)")
HEX = re.compile(r"#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b")
RGB = re.compile(r"rgba?\(\s*(\d{1,3})[\s,]+(\d{1,3})[\s,]+(\d{1,3})[^)]*\)")
PX = re.compile(r"(?<![\w.#-])(-?\d*\.?\d+)px\b")
OTHER_UNIT = re.compile(r"\d(rem|em|vw|vh|%|pt)\b|calc\(")
SPACE = re.compile(r"^(margin|padding)(-(top|right|bottom|left|inline|block)(-(start|end))?)?$|^(row-|column-)?gap$")


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The styles or tokens gave no result worth using."""


def colour(text: str) -> str:
    """``#rgb``, ``#rgba``, ``#rrggbb`` or ``#rrggbbaa`` as ``#rrggbb`` in lower case."""
    digits = text.lstrip("#").lower()
    if len(digits) in (3, 4):
        digits = "".join(c * 2 for c in digits[:3])
    return "#" + digits[:6]


def contrast(a: str, b: str) -> float:
    """The WCAG 2 contrast ratio of two ``#rrggbb`` colours, 1 to 21."""
    def light(c: str) -> float:
        parts = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, bl = (p / 12.92 if p <= 0.04045 else ((p + 0.055) / 1.055) ** 2.4 for p in parts)
        return 0.2126 * r + 0.7152 * g + 0.0722 * bl
    high, low = sorted((light(a), light(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def segments(name: str, text: str) -> list[tuple[int, str]]:
    """The CSS in a file as ``(line it starts on, text)``: all of a style sheet, a page's style blocks and attributes."""
    if not name.lower().endswith((".html", ".htm")):
        return [(1, text)]
    found = [(text.count("\n", 0, m.start(1)) + 1, m.group(1)) for m in re.finditer(r"<style[^>]*>(.*?)</style>", text, re.S | re.I)]
    found += [(text.count("\n", 0, m.start(2)) + 1, m.group(2)) for m in re.finditer(r"\bstyle\s*=\s*([\"'])(.*?)\1", text, re.S | re.I)]
    return found


def read_tokens(path: str) -> dict[str, Any]:
    try:
        doc = json.loads(Path(path).read_text())
        colours = doc.get("color") or {}
        colours = colours if isinstance(colours, dict) else {c: c for c in colours}
        tokens = {"color": {str(k): colour(str(v)) for k, v in colours.items()},
                  "size": {float(x) for x in doc.get("size") or []}, "space": {float(x) for x in doc.get("space") or []},
                  "pairs": list(doc.get("pairs") or [])}
    except (ValueError, OSError, AttributeError, TypeError):
        raise Failure(f"{path} is not a tokens file: an object with color (names to #rrggbb), size and space (px "
                      "lists) and pairs (text, on, min)") from None
    if not tokens["color"] or not all(HEX.fullmatch(v) for v in tokens["color"].values()):
        raise Failure(f"{path} names no colours as #rrggbb under color")
    return tokens


def tokens(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    unknown = set(params) - {"tokens", "styles"}
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    names = list(params.get("styles") or [])
    if not 1 <= len(names) <= STYLES_MAX:
        raise Refusal(f"params.styles lists 1 to {STYLES_MAX} style sheets or pages")
    held = read_tokens(str(params["tokens"]))
    allowed = set(held["color"].values())
    off, counts, unread, declarations = [], {"color": 0, "size": 0, "space": 0}, 0, 0

    def miss(kind: str, name: str, line: int, prop: str, value: str) -> None:
        counts[kind] += 1
        if len(off) < LISTED:
            off.append({"kind": kind, "file": name, "line": line, "property": prop, "value": value})
    for name in names:
        try:
            text = Path(name).read_text(errors="replace")
        except OSError:
            raise Failure(f"{name} cannot be read") from None
        for first, css in segments(name, text):
            css = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), css, flags=re.S)
            for found in DECLARATION.finditer(css):
                prop, value = found.group(1).lower(), found.group(2).strip()
                if prop.startswith("--"):
                    continue          # a custom property is where a token is defined
                declarations += 1
                line = first + css.count("\n", 0, found.start())
                seen = [colour(m.group(0)) for m in HEX.finditer(value)]
                seen += ["#%02x%02x%02x" % tuple(min(255, int(x)) for x in m.groups()) for m in RGB.finditer(value)]
                for c in seen:
                    if c not in allowed:
                        miss("color", name, line, prop, c)
                kind = "size" if prop == "font-size" else "space" if SPACE.match(prop) else None
                if kind:
                    unread += bool(OTHER_UNIT.search(value))
                    for px in PX.findall(value):
                        if float(px) != 0 and abs(float(px)) not in held[kind]:
                            miss(kind, name, line, prop, f"{px}px")
    pairs = []
    for pair in held["pairs"]:
        try:
            text, on = (held["color"].get(str(pair[k]), colour(str(pair[k]))) for k in ("text", "on"))
            ratio, least = contrast(text, on), float(pair.get("min", 4.5))
        except (KeyError, TypeError, ValueError, AttributeError):
            raise Failure("each of the tokens' pairs is {text, on, min}: two colour names or #rrggbb and a ratio") from None
        pairs.append({"text": pair["text"], "on": pair["on"], "ratio": round(ratio, 2), "min": least, "ok": ratio >= least})
    checks = [{"id": f"off_token_{kind}", "ok": not counts[kind], "value": counts[kind], "limit": 0,
               "note": f"{kind} values written in the styles that are not tokens"} for kind in counts]
    low = [p for p in pairs if not p["ok"]]
    checks.append({"id": "contrast", "ok": not low, "value": len(low), "limit": 0,
                   "note": "token pairs under their contrast ratio (WCAG 2)"})
    report = {"op": "measure.tokens", "files": len(names), "declarations": declarations, "off_token": off,
              "unread": unread, "contrast": pairs, "checks": checks, "failed": [c["id"] for c in checks if not c["ok"]],
              "verdict": "pass" if all(c["ok"] for c in checks) else "fail",
              "reads": "the CSS as written, not the computed page; rem, em, calc and named colours are unread"}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "tokens.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"verdict": report["verdict"], "failed": report["failed"], "off_token": sum(counts.values()), "unread": unread}
