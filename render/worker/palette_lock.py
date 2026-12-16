"""``image.palette_lock``: whether every frame of a pixel animation keeps to one palette, and the frames snapped onto
it when asked. Each frame's opaque pixels are counted against the palette (the one given, or the first frame's own
colours); ``fix`` writes each frame with every stray pixel moved to its nearest palette colour; ``outline`` measures
how much of each frame's silhouette edge carries the outline colour, so a frame that lost its outline shows. Pillow
and numpy."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
FRAMES_MAX = 240
PALETTE_MAX = 64
#: The eye's weights for red, green and blue when two colours are compared (Rec. 601 luma).
EYE = (0.299, 0.587, 0.114)


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The pictures gave no result worth using."""


def _code(rgb: Any) -> Any:
    return (rgb[..., 0].astype("int64") << 16) | (rgb[..., 1].astype("int64") << 8) | rgb[..., 2].astype("int64")


def _hex(code: int) -> str:
    return f"#{int(code):06x}"


def lock(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        raise Absent("this image lacks numpy or Pillow") from None
    unknown = set(params) - {"frames", "palette", "fix", "outline"}
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    names = list(params.get("frames") or [])
    if not 1 <= len(names) <= FRAMES_MAX:
        raise Refusal(f"params.frames lists 1 to {FRAMES_MAX} pictures")
    frames = []
    for name in names:
        try:
            with Image.open(name) as opened:
                frames.append(np.asarray(opened.convert("RGBA")).copy())
        except (OSError, ValueError):
            raise Failure(f"{name} is not a picture") from None
    solid = [frame[:, :, 3] >= 128 for frame in frames]
    if params.get("palette"):
        palette = np.array([int(str(c).lstrip("#"), 16) for c in params["palette"]], dtype=np.int64)
    else:
        palette = np.unique(_code(frames[0][:, :, :3])[solid[0]])
        if not 1 <= len(palette) <= PALETTE_MAX:
            raise Failure(f"the first frame has {len(palette)} colours: give params.palette (up to {PALETTE_MAX})")
    table = np.stack([(palette >> 16) & 255, (palette >> 8) & 255, palette & 255], axis=1).astype(np.float64)
    edge = params.get("outline")
    edge_colour = None if not edge else int(str(edge[0] if isinstance(edge, list) else edge).lstrip("#"), 16)
    rows, used, total_off = [], set(), 0
    for index, (frame, opaque) in enumerate(zip(frames, solid)):
        codes = _code(frame[:, :, :3])
        stray = opaque & ~np.isin(codes, palette)
        used |= set(np.unique(codes[opaque & ~stray]).tolist())
        found, counts = np.unique(codes[stray], return_counts=True)
        worst = sorted(zip(counts.tolist(), found.tolist()), reverse=True)[:8]
        row = {"frame": names[index], "opaque": int(opaque.sum()), "off_palette": int(stray.sum()),
               "strays": [{"colour": _hex(c), "pixels": n} for n, c in worst]}
        total_off += row["off_palette"]
        if edge_colour is not None:
            inside = np.pad(opaque, 1)
            rim = opaque & ~(inside[:-2, 1:-1] & inside[2:, 1:-1] & inside[1:-1, :-2] & inside[1:-1, 2:])
            row["outline_share"] = round(float((codes[rim] == edge_colour).mean()), 3) if rim.any() else None
        if params.get("fix"):
            if len(found):
                colours = np.stack([(found >> 16) & 255, (found >> 8) & 255, found & 255], axis=1).astype(np.float64)
                gap = (((colours[:, None, :] - table[None, :, :]) ** 2) * np.array(EYE)).sum(axis=2)
                to = dict(zip(found.tolist(), table[gap.argmin(axis=1)].astype(np.uint8)))
                for y, x in zip(*np.nonzero(stray)):
                    frame[y, x, :3] = to[int(codes[y, x])]
            (OUT / "frames").mkdir(parents=True, exist_ok=True)
            Image.fromarray(frame).save(OUT / "frames" / f"{index + 1:04d}.png")
        rows.append(row)
    shares = [row["outline_share"] for row in rows if row.get("outline_share") is not None]
    checks = [{"id": "locked", "ok": not total_off, "value": total_off, "limit": 0,
               "note": "opaque pixels, over every frame, whose colour is not on the palette"}]
    if shares:
        spread = round(max(shares) - min(shares), 3)
        checks.append({"id": "outline", "ok": spread <= 0.1, "value": spread, "limit": 0.1,
                       "note": "the widest gap between two frames in the share of the silhouette edge that carries the outline colour"})
    report = {"op": "image.palette_lock", "palette": [_hex(c) for c in palette.tolist()], "frames": rows,
              "unused": [_hex(c) for c in palette.tolist() if c not in used], "fixed": bool(params.get("fix")),
              "checks": checks, "failed": [c["id"] for c in checks if not c["ok"]],
              "verdict": "pass" if all(c["ok"] for c in checks) else "fail"}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "palette_lock.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"verdict": report["verdict"], "failed": report["failed"], "off_palette": total_off, "frames": len(rows)}
