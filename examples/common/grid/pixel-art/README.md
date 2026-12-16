# Pixel art: first test (written, not run)

Runs with `sandbox.run` (`runtime` python, `entry` sprite.py). Pillow is in the image.

The three checks, written to `out/report.json` by the script:
1. Each frame has at most 8 colours.
2. Each 512 px frame equals its 32 px frame enlarged by exactly 16 (corner pixels of every block compared).
3. Alpha is only 0 or 255.

Unconfirmed: where `sandbox.run` collects outputs from (the script writes to `out/`). The cube is simple on purpose; the test proves the drawing route and the report, not the art.
