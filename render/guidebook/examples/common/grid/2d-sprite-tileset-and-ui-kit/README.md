# 2D sprite, tileset and UI kit: smallest useful version (written, not run)

File: `kit.py`. It holds the kit spec (cell 16, nine colours, baseline, light from the top left), draws four tiles, a four-frame coin and a two-state button, and packs them with 1 px padding and 1 px extrusion on tiles.

Recipe, in order:
1. `sandbox.run` (`runtime` python, `entry` kit.py): `out/sheet.png`, `out/sheet.json`, `out/tile_test.png`, `out/report.json`.
2. `image.sheet` or a plain look at `out/tile_test.png`: no seams on the 3 by 3 repeats.
3. `image.pixel_clean` is not needed here, because every pixel is drawn from the palette.
4. For an engine-specific data file, the proposed `sprite.pack` (not live) would replace the packing part of the script.

Acceptance, from `out/report.json`: no colour outside the nine in the spec; alpha only 0 or 255; ten frames in the data file, each inside the sheet; the image is delivered with its data file.

Unconfirmed: the picture itself, since nothing was run (`python3 -m py_compile` passed); the specks rule is simple and may read as a pattern, which a seed change fixes.
