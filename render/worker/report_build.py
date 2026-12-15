"""``report.build``: an engineering report as a PDF from measured numbers, figures and the call's own prose. The doc
file holds the title and the sections; every number in the prose is written as ``{{name}}`` and comes from the numbers
file (a value, its unit, an interval and the digits to show), never typed by hand. Each section may cite figures and a
table of named numbers. The report is written as Typst source and compiled by the image's Typst; report.json lists
every number with where it is cited, the numbers never cited, and the figures used. A name the numbers file lacks
refuses the call before anything is written. Standard library and the image's Typst."""
from __future__ import annotations

import json
import math
import re
import subprocess
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
PLACE = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_.]*)\s*\}\}")
FIGURE_SUFFIXES = (".png", ".jpg", ".jpeg", ".svg")
SECTIONS_MAX, FIGURES_MAX = 40, 40


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The report gave no result worth using."""


def _load(path: str, what: str) -> Any:
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError) as error:
        raise Refusal(f"params.{what} is not a readable JSON file: {error}") from None


def _number(name: str, raw: Any) -> dict[str, Any]:
    entry = raw if isinstance(raw, dict) else {"value": raw}
    value = entry.get("value")
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise Refusal(f"number {name!r} has no finite value")
    interval = entry.get("interval")
    if interval is not None and (not isinstance(interval, list) or len(interval) != 2
                                 or not all(isinstance(v, (int, float)) for v in interval)):
        raise Refusal(f"number {name!r}: interval is [low, high]")
    return {"value": value, "unit": str(entry.get("unit", "")), "interval": interval,
            "digits": int(entry.get("digits", 3)), "source": str(entry.get("source", ""))}


def shown(n: Mapping[str, Any]) -> str:
    """The number as the report writes it: ``digits`` significant figures, its unit, and its interval if any."""
    def fmt(v: float) -> str:
        return f"{v:.{max(1, n['digits'])}g}"
    text = fmt(n["value"])
    if n["interval"]:
        text += f" [{fmt(n['interval'][0])}, {fmt(n['interval'][1])}]"
    return f"{text} {n['unit']}".strip()


def _escape(text: str) -> str:
    """Prose as Typst markup that typesets literally (no markup, no code, no maths)."""
    return re.sub(r"([\\#$*_`<>@\[\]~/=+-])", r"\\\1", text)


def _string(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def build(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    unknown = set(params) - {"doc", "numbers", "figures"}
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    doc = _load(str(params["doc"]), "doc")
    raw = _load(str(params["numbers"]), "numbers")
    if not isinstance(doc, dict) or not isinstance(doc.get("sections"), list) or not doc["sections"]:
        raise Refusal("the doc file is an object with a title and a non-empty sections list")
    if len(doc["sections"]) > SECTIONS_MAX:
        raise Refusal(f"the doc has {len(doc['sections'])} sections; at most {SECTIONS_MAX}")
    if not isinstance(raw, dict) or not raw:
        raise Refusal("the numbers file is an object of named numbers")
    numbers = {name: _number(name, value) for name, value in raw.items()}
    given = [str(f) for f in params.get("figures") or []]
    if len(given) > FIGURES_MAX or any(not f.lower().endswith(FIGURE_SUFFIXES) for f in given):
        raise Refusal(f"params.figures lists at most {FIGURES_MAX} pictures (.png, .jpg or .svg)")
    cited: dict[str, list[str]] = {}
    figures_used: list[str] = []
    missing: set[str] = set()
    body = []
    title = str(doc.get("title", "Report"))
    body += ['#set document(title: ' + _string(title) + ')', '#set page(paper: "a4", margin: 2cm, numbering: "1")',
             '#set text(size: 10.5pt)', '#set heading(numbering: "1.")', '#align(center, text(17pt)[*' + _escape(title) + '*])']
    if doc.get("author"):
        body.append('#align(center)[' + _escape(str(doc["author"])) + ']')
    for index, section in enumerate(doc["sections"], 1):
        heading = str(section.get("heading", f"Section {index}"))
        body.append("= " + _escape(heading))

        def put(match: re.Match, where: str = heading) -> str:
            name = match.group(1)
            if name not in numbers:
                missing.add(name)
                return ""
            cited.setdefault(name, []).append(where)
            return "\x00" + shown(numbers[name]) + "\x01"
        text = PLACE.sub(put, str(section.get("text", "")))
        body.append(_escape(text).replace("\x00", "*").replace("\x01", "*"))
        table = section.get("table") or []
        if table:
            for name in table:
                if name not in numbers:
                    missing.add(str(name))
                else:
                    cited.setdefault(name, []).append(heading + " (table)")
            rows = ", ".join(f"[{_escape(str(n))}], [{_escape(shown(numbers[n]))}], [{_escape(numbers[n]['source'])}]"
                             for n in table if n in numbers)
            body.append(f"#table(columns: 3, [*Quantity*], [*Value*], [*Source*], {rows})")
        for fig in section.get("figures") or []:
            entry = fig if isinstance(fig, dict) else {"file": fig}
            file = str(entry.get("file", ""))
            if file not in given:
                raise Refusal(f"section {heading!r} cites figure {file!r}, which params.figures does not list")
            caption = PLACE.sub(lambda m: shown(numbers[m.group(1)]) if m.group(1) in numbers else (missing.add(m.group(1)) or ""),
                                str(entry.get("caption", "")))
            figures_used.append(file)
            body.append(f'#figure(image({_string("/" + file)}, width: 85%), caption: [{_escape(caption)}])')
    if missing:
        raise Refusal(f"the doc cites {', '.join(sorted(missing))}, which the numbers file does not hold")
    typst = tools.get("typst")
    if not typst or not Path(typst).exists():
        raise Absent("the image's Typst (tools typst) is not here")
    OUT.mkdir(parents=True, exist_ok=True)
    source = "\n\n".join(body) + "\n"
    (OUT / "report.typ").write_text(source)
    done = subprocess.run([typst, "compile", "--root", ".", str(OUT / "report.typ"), str(OUT / "report.pdf")],
                          capture_output=True, text=True, timeout=240, check=False)
    if done.returncode != 0 or not (OUT / "report.pdf").is_file():
        raise Failure(f"Typst did not compile the report: {(done.stderr or done.stdout)[-400:]}")
    checks = [{"id": "every_number_from_file", "ok": True, "value": sum(len(v) for v in cited.values()),
               "note": "every {{name}} in the prose, captions and tables resolved from the numbers file"},
              {"id": "shown_in_source", "ok": all(_escape(shown(numbers[n])) in source for n in cited), "value": len(cited),
               "note": "each cited number's written form stands in the compiled source"},
              {"id": "figures_cited", "ok": set(figures_used) == set(given), "value": len(set(figures_used)),
               "limit": len(given), "note": "every figure the call names is cited by a section"}]
    report = {"op": "report.build", "title": title, "pdf": "out/report.pdf", "source": "out/report.typ",
              "numbers": {n: {**numbers[n], "shown": shown(numbers[n]), "cited_in": cited.get(n, [])} for n in numbers},
              "uncited": sorted(set(numbers) - set(cited)), "figures": figures_used, "checks": checks,
              "failed": [c["id"] for c in checks if not c["ok"]],
              "verdict": "pass" if all(c["ok"] for c in checks) else "fail"}
    (OUT / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"verdict": report["verdict"], "numbers_cited": len(cited), "uncited": len(report["uncited"]),
            "figures": len(figures_used)}
