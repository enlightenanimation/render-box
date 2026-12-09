"""``manim.render``'s object log (``trace: true``): what the scene draws, frame by frame, as ``render.trace.v1``.

``tool_run.verb_manim`` runs Manim through this file instead of ``python -m manim``: it wraps the Cairo renderer's
``update_frame`` (every frame Manim draws passes through it, at the renderer's own time) to log the scene's mobjects,
then hands the same arguments to Manim's command line. A text mobject (``Text``, ``MarkupText``, ``Tex``, ``MathTex``:
anything with ``text`` or ``tex_string``) is one element; a group is opened into its members; any other mobject is one
element with its class as its type. Each carries its box in pixels (y down) through the camera's frame, its fill
colour (its stroke's when unfilled), its opacity and its text. Fully transparent mobjects draw nothing and are left
out. Frames held still (a ``wait`` with nothing moving) are not redrawn, so they are not logged again. Writes
``out/trace.json`` when Manim exits.

The pure parts (``to_pixels``, ``trace_doc``) take plain numbers so the contract tests run them without Manim.
"""
from __future__ import annotations

import atexit
import json
import os
import sys
from typing import Any, Iterator

SCHEMA = "render.trace.v1"
OUT = os.path.join("out", "trace.json")
FRAMES_MAX = 7200
GROUPS = ("VGroup", "Group", "VDict")


def to_pixels(left: float, right: float, top: float, bottom: float, centre: tuple[float, float],
              frame_w: float, frame_h: float, px_w: int, px_h: int) -> list[float]:
    """A box in scene units (y up, around the camera's frame centre) to ``[x, y, w, h]`` in pixels from the top left."""
    x0 = (left - centre[0] + frame_w / 2) / frame_w * px_w
    x1 = (right - centre[0] + frame_w / 2) / frame_w * px_w
    y0 = (centre[1] + frame_h / 2 - top) / frame_h * px_h
    y1 = (centre[1] + frame_h / 2 - bottom) / frame_h * px_h
    return [round(x0, 2), round(y0, 2), round(x1 - x0, 2), round(y1 - y0, 2)]


def trace_doc(width: int, height: int, fps: float, frames: list[dict[str, Any]]) -> dict[str, Any]:
    return {"schema": SCHEMA, "engine": "manim", "width": width, "height": height, "fps": fps, "frames": frames}


def _text_of(mob: Any) -> str | None:
    for key in ("text", "tex_string"):
        value = getattr(mob, key, None)
        if isinstance(value, str):
            return value
    return None


def leaves(mob: Any) -> Iterator[Any]:
    if _text_of(mob) is None and type(mob).__name__ in GROUPS and mob.submobjects:
        for sub in mob.submobjects:
            yield from leaves(sub)
    else:
        yield mob


def _hex(colour: Any) -> str | None:
    if colour is None:
        return None
    to_hex = getattr(colour, "to_hex", None)
    return (to_hex() if callable(to_hex) else str(colour)).lower()[:7]


def element(mob: Any, camera: Any) -> dict[str, Any] | None:
    fill = float(mob.get_fill_opacity()) if hasattr(mob, "get_fill_opacity") else 1.0
    stroke = float(mob.get_stroke_opacity()) if hasattr(mob, "get_stroke_opacity") else 0.0
    if max(fill, stroke) <= 0:
        return None
    centre = camera.frame_center if hasattr(camera, "frame_center") else (0.0, 0.0)
    box = to_pixels(float(mob.get_left()[0]), float(mob.get_right()[0]), float(mob.get_top()[1]),
                    float(mob.get_bottom()[1]), (float(centre[0]), float(centre[1])), float(camera.frame_width),
                    float(camera.frame_height), int(camera.pixel_width), int(camera.pixel_height))
    colour = mob.get_fill_color() if fill > 0 and hasattr(mob, "get_fill_color") else (
        mob.get_stroke_color() if hasattr(mob, "get_stroke_color") else mob.get_color())
    text = _text_of(mob)
    row: dict[str, Any] = {"id": f"{type(mob).__name__}-{id(mob):x}", "kind": "text" if text is not None else "box",
                           "type": type(mob).__name__, "box": box, "color": _hex(colour),
                           "opacity": round(max(fill, stroke), 4)}
    if text is not None:
        row["text"] = text
        row["font_px"] = box[3]
    return row


def main() -> None:
    from manim.__main__ import main as manim_main  # noqa: PLC0415 - the image's Manim Community
    from manim.renderer.cairo_renderer import CairoRenderer  # noqa: PLC0415

    frames: list[dict[str, Any]] = []
    state: dict[str, Any] = {}
    drawn = CairoRenderer.update_frame

    def update_frame(self: Any, scene: Any, *args: Any, **kwargs: Any) -> Any:
        result = drawn(self, scene, *args, **kwargs)
        if not getattr(self, "skip_animations", False) and len(frames) < FRAMES_MAX:
            cam = self.camera
            state.update(width=int(cam.pixel_width), height=int(cam.pixel_height), fps=float(cam.frame_rate))
            t = round(float(self.time), 6)
            rows = [row for top in scene.mobjects for mob in leaves(top) if (row := element(mob, cam)) is not None]
            entry = {"t": t, "frame": round(t * state["fps"]), "elements": rows}
            if frames and frames[-1]["t"] == t:
                frames[-1] = entry
            else:
                frames.append(entry)
        return result

    CairoRenderer.update_frame = update_frame

    def write() -> None:
        if not frames:
            return
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        with open(OUT, "x") as handle:
            json.dump(trace_doc(state["width"], state["height"], state["fps"], frames), handle, sort_keys=True,
                      separators=(",", ":"))

    atexit.register(write)
    sys.argv = ["manim", *sys.argv[1:]]
    manim_main()


if __name__ == "__main__":
    main()
