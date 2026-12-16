# Swiss grid typography: first test

Runs with `sandbox.run` (`runtime` python, `entry` `src/draw.py`): copy `draw.py`, `look.json` and `brief.json` into `src/`.
Writes `out/frame.png` (480 by 270) and `out/frame.svg` (the layout).

The checks:
1. `measure.layout` on `out/frame.svg`: no blocker.
2. `measure.grade` on `out/frame.png` with a swatch of the palette in `look.json` as reference: the readings under Grade and finish in `docs/styles/swiss-international-grid.md`.

Set `"kind": "chart"` with `rows`, `bar_w` and `title` in `brief.json` for the bar-chart take.
