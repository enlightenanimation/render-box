"""``image.mypaint``: strokes painted with libmypaint (MyPaint's brush engine, ISC) and its brush set (mypaint-brushes,
CC0-1.0): pencil, charcoal, ink, watercolour-like wet brushes and more, each stroke a list of points with pressure.

The painting is done by ``mypaint-strokes`` (``mypaint_strokes.c``, compiled into the image against libmypaint);
this file checks the strokes file, turns it into that program's commands, lays the paint over the background with
Pillow and measures the result. The same strokes paint the same pixels: libmypaint seeds its own random numbers.
"""
from __future__ import annotations

import colorsys
import json
import math
import subprocess
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
STROKES_MAX = 2000
POINTS_MAX = 200000
BRUSHES = "/usr/share/mypaint-data/2.0/brushes"


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The strokes gave no result worth using."""


def hex_rgb(text: str) -> tuple[float, float, float]:
    t = str(text).lstrip("#")
    if len(t) != 6 or any(c not in "0123456789abcdefABCDEF" for c in t):
        raise Refusal(f"colour {text!r} is not #rrggbb")
    return tuple(int(t[i:i + 2], 16) / 255 for i in (0, 2, 4))


def brushes(root: str) -> list[str]:
    return sorted(str(p.relative_to(root).with_suffix("")) for p in Path(root).rglob("*.myb"))


def commands(doc: Mapping[str, Any], root: str) -> list[str]:
    """The program's command lines for a strokes document (refused by name when it is not one)."""
    w, h = int(doc.get("width", 0)), int(doc.get("height", 0))
    if not (1 <= w <= 8192 and 1 <= h <= 8192):
        raise Refusal("width and height are 1 to 8192")
    strokes = doc.get("strokes")
    if not isinstance(strokes, list) or not 1 <= len(strokes) <= STROKES_MAX:
        raise Refusal(f"strokes is a list of 1 to {STROKES_MAX}")
    lines, total, known = [f"size {w} {h}"], 0, None
    for n, s in enumerate(strokes):
        name = s.get("brush", "default")
        if name == "default":
            lines.append("brush default")
        else:
            path = Path(root) / f"{name}.myb"
            if ".." in Path(name).parts or not path.is_file():
                known = known or brushes(root)
                raise Refusal(f"stroke {n}: no brush {name!r}; the image has {', '.join(known[:40])}"
                              + (" ..." if len(known) > 40 else ""))
            lines.append(f"brush {path}")
        hue, sat, val = colorsys.rgb_to_hsv(*hex_rgb(s.get("color", "#000000")))
        radius = float(s.get("radius", 4))
        if not 0.2 <= radius <= 200:
            raise Refusal(f"stroke {n}: radius is 0.2 to 200 px")
        lines += [f"set color_h {hue:.6f}", f"set color_s {sat:.6f}", f"set color_v {val:.6f}",
                  f"set radius_logarithmic {math.log(radius):.6f}"]
        if "opacity" in s:
            lines.append(f"set opaque {min(max(float(s['opacity']), 0.0), 1.0):.6f}")
        for cname, value in (s.get("settings") or {}).items():
            if not str(cname).replace("_", "").isalnum():
                raise Refusal(f"stroke {n}: setting {cname!r} is not a libmypaint cname")
            lines.append(f"set {cname} {float(value):.6f}")
        points = s.get("points")
        if not isinstance(points, list) or len(points) < 2:
            raise Refusal(f"stroke {n}: points is a list of at least two [x, y, pressure, dt]")
        total += len(points)
        if total > POINTS_MAX:
            raise Refusal(f"at most {POINTS_MAX} points in all")
        x0, y0 = float(points[0][0]), float(points[0][1])
        lines.append(f"stroke {x0:.3f} {y0:.3f}")
        for p in points:
            pressure = float(p[2]) if len(p) > 2 else 0.8
            dt = float(p[3]) if len(p) > 3 else 1 / 120
            if not (0 <= pressure <= 1 and 0 < dt <= 1):
                raise Refusal(f"stroke {n}: pressure is 0 to 1 and dt is above 0 and at most 1 s")
            lines.append(f"p {float(p[0]):.3f} {float(p[1]):.3f} {pressure:.4f} {dt:.6f}")
    return lines


def paint(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    from PIL import Image
    unknown = set(params) - {"strokes", "background"}
    if unknown:
        raise Refusal(f"image.mypaint takes strokes and background, not {sorted(unknown)}")
    program = tools.get("mypaint-strokes")
    if not program or not Path(program).exists() or not Path(BRUSHES).is_dir():
        raise Absent("this image carries no libmypaint painter and brushes")
    try:
        doc = json.loads(Path(params["strokes"]).read_text())
    except (OSError, ValueError) as e:
        raise Refusal(f"params.strokes is not a JSON file: {e}") from None
    lines = commands(doc, BRUSHES)
    w, h = int(doc["width"]), int(doc["height"])
    OUT.mkdir(exist_ok=True)
    raw = OUT / ".paint.rgba"
    done = subprocess.run([program, str(raw)], input="\n".join(lines) + "\n", capture_output=True, text=True, timeout=1500)
    if done.returncode != 0 or not raw.is_file():
        raise Failure((done.stderr or "mypaint-strokes stopped").strip()[-400:])
    stats = json.loads(done.stdout.strip().splitlines()[-1])
    paint_layer = Image.frombytes("RGBA", (w, h), raw.read_bytes())
    raw.unlink()
    background = params.get("background", doc.get("background", "#ffffff"))
    if background and str(background).startswith("#"):
        base = Image.new("RGBA", (w, h), tuple(round(c * 255) for c in hex_rgb(background)) + (255,))
    elif background:
        base = Image.open(background).convert("RGBA")
        if base.size != (w, h):
            raise Refusal(f"the background is {base.size[0]}x{base.size[1]}, the strokes {w}x{h}")
    else:
        base = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    painted = Image.alpha_composite(base, paint_layer)
    painted.save(OUT / "painted.png")
    paint_layer.save(OUT / "paint_layer.png")
    report = {**stats, "ink_share": round(stats["inked_pixels"] / (w * h), 5),
              "brushes": sorted({s.get("brush", "default") for s in doc["strokes"]})}
    (OUT / "mypaint.json").write_text(json.dumps(report, indent=1))
    return {"strokes": stats["strokes"]}
