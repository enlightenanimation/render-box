# Plotter and geometric line art: first test (written, not run)

Runs with `sandbox.run` (`runtime` python, `entry` plot.py, optional `argv` with a seed).

The three checks:
1. The SVG's line group has `fill="none"` and one `stroke-width`; the only filled element is the paper rectangle.
2. The 512 px PNG has ink coverage between 5% and 40% (`out/report.json`).
3. Two runs with the same seed give the same `svg_sha256`.

Unconfirmed: the `resvg` flag spelling on the image; whether 200 lines at 6 px spacing reach 5% coverage (raise the stroke or the count if not). The test plan's first check says "no fill other than none"; the paper rectangle is a fill, so either drop the rectangle or read the check as applying to paths.
