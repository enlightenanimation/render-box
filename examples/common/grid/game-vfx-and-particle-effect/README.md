# Game VFX and particle effect: smallest source-only world (written, not run)

The world is every file here except this README: `src/burst.frag`, `src/look.md`, `world.render.json`. `world.render.json` is the recipe: its `op` and `params` are the call the world rebuilds with, and `sources` lists every other file.

Calls, in order:
1. `glsl.render` (`shader` src/burst.frag, `still` true): one picture to check the shader compiles.
2. `glsl.render` with the recipe's parameters: the 30-frame effect.
3. `ffmpeg.run` to pull the 30 frames, then `image.sheet` (`columns` 6): the flipbook contact sheet.
4. `measure.visual` against the parent's sheet (`expect` changed) after each edit.

Acceptance: frames 0 and 29 are black; the brightest frame is one of the first five; nothing touches the square's edge; the sheet reads as one burst with no popping spark.

Unconfirmed: whether `iTime` at the last frame reaches `LIFE` exactly; the engine-ready flipbook (power-of-two atlas, premultiplied or additive export) is packing this world does not do; whether `still` renders time 0 (black here) or another moment.
