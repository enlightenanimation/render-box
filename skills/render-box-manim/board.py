"""A Manim Community scene drawn as chalk on a slate board, for an insert mapped onto the board prop in a set.

Rendered by ``manim.render {"script": "board.py", "scene": "OrbitBoard", "quality": "m", "fps": 24,
"format": "webm"}`` to ``out/OrbitBoard.webm``. Run times are whole multiples of 1/24 s, so the frame count is
exact: 24 + 36 + 72 + 12 = 144 frames (6.0 s). No words on the board: a drawing reads in any language and
raises no OCR hit. The background is the slate's colour, not transparent, so the prop's material can use the
video directly as its base colour.
"""
from manim import (Circle, Create, Dot, Ellipse, Scene, ValueTracker, linear)

SLATE = "#1f2a24"   # the board prop's paint, from the set's palette
CHALK = "#ece6d2"


class OrbitBoard(Scene):
    def construct(self) -> None:
        self.camera.background_color = SLATE
        sun = Circle(radius=0.35, color=CHALK, stroke_width=7)
        orbit = Ellipse(width=6.0, height=3.2, color=CHALK, stroke_width=4)
        planet = Dot(radius=0.13, color=CHALK)
        phase = ValueTracker(0.0)
        planet.add_updater(lambda m: m.move_to(orbit.point_from_proportion(phase.get_value() % 1.0)))
        self.play(Create(sun), run_time=1.0)       # 24 frames: the teacher's first stroke
        self.play(Create(orbit), run_time=1.5)     # 36 frames
        self.add(planet)
        self.play(phase.animate.set_value(1.0), run_time=3.0, rate_func=linear)   # 72 frames: one orbit
        self.wait(0.5)                             # 12 frames: hold for the cut
