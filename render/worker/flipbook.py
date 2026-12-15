"""``sprite.flipbook``: the frames of an effect laid on one grid sheet with the frame data an engine reads, and the
three things a flipbook fails on, measured: colour touching a cell's border (it bleeds into the next cell when the
engine filters), a loop whose last frame does not flow into its first, and a one-shot that does not start and end
empty. Pillow and numpy; every cell is read back out of the sheet before anything is written."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
FRAMES_MAX = 256
MAX_SIDE = 8192
#: Alpha at or under this (of 255) is empty.
ALPHA_FLOOR = 8


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The pictures gave no result worth using."""


def change(a: Any, b: Any) -> float:
    """How far two frames differ, 0 to 255: the mean absolute difference of colour weighted by alpha, and of alpha."""
    import numpy as np
    pa, pb = a[:, :, :3] * a[:, :, 3:] / 255.0, b[:, :, :3] * b[:, :, 3:] / 255.0
    return float((np.abs(pa - pb).mean() + np.abs(a[:, :, 3] - b[:, :, 3]).mean()) / 2)


def touches(a: Any, border: int) -> bool:
    alpha = a[:, :, 3]
    return bool(max(alpha[:border].max(), alpha[-border:].max(), alpha[:, :border].max(), alpha[:, -border:].max()) > ALPHA_FLOOR)


def flipbook(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        raise Absent("this image lacks numpy or Pillow") from None
    unknown = set(params) - {"frames", "columns", "loop", "border", "max_seam", "fps"}
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    names = list(params.get("frames") or [])
    if not 2 <= len(names) <= FRAMES_MAX:
        raise Refusal(f"params.frames lists 2 to {FRAMES_MAX} pictures")
    pictures = []
    for name in names:
        try:
            with Image.open(name) as opened:
                pictures.append(opened.convert("RGBA"))
        except (OSError, ValueError):
            raise Failure(f"{name} is not a picture") from None
    width, height = pictures[0].size
    odd = [n for n, p in zip(names, pictures) if p.size != (width, height)]
    if odd:
        raise Failure(f"{odd[0]} is not {width}x{height} like the first frame: a flipbook's cells are one size")
    count = len(pictures)
    columns = int(params.get("columns") or math.ceil(math.sqrt(count)))
    rows = math.ceil(count / columns)
    if columns * width > MAX_SIDE or rows * height > MAX_SIDE:
        raise Failure(f"{count} frames of {width}x{height} in {columns} columns need a sheet of {columns * width}x"
                      f"{rows * height}: the most is {MAX_SIDE} a side")
    border, loop = int(params.get("border", 1)), bool(params.get("loop", True))
    data = [np.asarray(p, dtype=np.float32) for p in pictures]
    bleed = [i + 1 for i, a in enumerate(data) if border and touches(a, border)]
    steps = [change(data[i], data[i + 1]) for i in range(count - 1)]
    typical = float(np.median(steps))
    checks = [{"id": "cell_bleed", "ok": not bleed, "value": bleed, "limit": [],
               "note": f"frames (from 1) with colour in the outer {border} px of the cell"}]
    if loop:
        seam, most = change(data[-1], data[0]), max(typical * float(params.get("max_seam", 1.5)), 0.5)
        held = seam == 0 and typical > 0   # the last frame repeats the first: the loop shows that pose twice, a hitch
        checks.append({"id": "seam", "ok": seam <= most and not held, "value": round(seam, 3), "limit": round(most, 3),
                       "note": "the last frame repeats the first, so the loop holds a frame" if held else
                       "the change from the last frame to the first, against the typical change between neighbours"})
    else:
        ends = [i + 1 for i in (0, count - 1) if data[i][:, :, 3].max() > ALPHA_FLOOR]
        checks.append({"id": "empty_ends", "ok": not ends, "value": ends, "limit": [],
                       "note": "a one-shot's first and last frames are empty"})
    sheet = Image.new("RGBA", (columns * width, rows * height), (0, 0, 0, 0))
    for i, picture in enumerate(pictures):
        sheet.paste(picture, ((i % columns) * width, (i // columns) * height))
    for i, picture in enumerate(pictures):
        x, y = (i % columns) * width, (i // columns) * height
        if sheet.crop((x, y, x + width, y + height)).tobytes() != picture.tobytes():
            raise Failure(f"frame {i + 1} read back from the sheet is not its picture")
    OUT.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT / "flipbook.png")
    report = {"schema": "render.flipbook.v1", "op": "sprite.flipbook", "image": "flipbook.png", "cell": {"w": width, "h": height},
              "columns": columns, "rows": rows, "frames": count, "fps": params.get("fps"), "loop": loop,
              "order": "row by row from the top left", "typical_change": round(typical, 3), "checks": checks,
              "failed": [c["id"] for c in checks if not c["ok"]],
              "verdict": "pass" if all(c["ok"] for c in checks) else "fail", "read_back": "every cell equal"}
    (OUT / "flipbook.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"verdict": report["verdict"], "failed": report["failed"], "frames": count, "sheet": [columns * width, rows * height]}
