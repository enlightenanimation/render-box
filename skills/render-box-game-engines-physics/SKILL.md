---
name: render-box-game-engines-physics
description: Capture a Godot scene, a 2D game engine scene (Phaser, PixiJS, KAPLAY, PlayCanvas) or a physics toy (Rapier, Jolt) as film frames on Render Box through sandbox.run and web.capture. Load it when a person wants game-engine or physics motion rendered to video, before you pick an engine, and before you let any engine run on its own clock.
---

# Game engines and physics on Render Box

Read `render-box` first for the call flow, `render-box-timefunc` for the rule that a frame is a pure function of its
number, and `render-box-pages` before you capture a page. Frames are film, not slides: an engine draws a place, a
body and light, never a score, a health bar, a menu or any other interface on a frame.

No op of its own. Everything here runs in `sandbox.run`, or in a page given to `web.capture`, on the **open image only**.
The image's second tool group carries these tools, and its build runs one small check of each; the recipes here have
not been run. Probe first: `ls /opt/tools/bin/godot /opt/tools/vendor`.

## Where the tools are

| Tool | Where | Notes |
| --- | --- | --- |
| godot 4.7.2 | `godot` on PATH | editor binary, no export templates; `--headless` runs scripts, Movie Maker writes PNG frames and a WAV |
| xvfb | `xvfb-run` | the display Godot's Movie Maker draws into (Compatibility renderer on a software GL driver) |
| rapier2d-compat, rapier3d-compat | `/opt/tools/vendor/rapier/rapier2d.mjs`, `rapier3d.mjs` | physics, WebAssembly inlined; `await R3.init()`, then `new R3.World({x, y, z})` and `world.step()` |
| jolt-physics | `/opt/tools/vendor/jolt-physics/jolt-physics.js` | physics, WebAssembly inlined; `await initJolt()`, `jolt.Step(1 / 60, 1)`; its layer tables need a setup the image check holds and this skill does not, so Jolt in a page is unproven |
| phaser, pixi.js, kaplay, playcanvas | `/opt/tools/vendor/`: `phaser/phaser.esm.min.js`, `pixi/pixi.min.mjs`, `kaplay/kaplay.mjs`, `playcanvas/playcanvas.min.mjs` | 2D and light 3D engines for a page |
| node | `/opt/tools/node/bin/node` | runs a physics bake without a browser |

Only five libraries (three 0.147.0, babylon, p5, d3, lottie) are copied beside a `web.capture` page for you; GSAP is not carried on the open image (refused `NOT_IN_IMAGE`). These
engines are not: a page that needs one must receive its files as inputs under `vendor/`, and you copy them out of
`/opt/tools/vendor` in an earlier `sandbox.run` (`mkdir -p out/vendor && cp -r /opt/tools/vendor/rapier out/vendor/`), then name the stored
files in the capture. Whether `web.capture` then loads them as modules is **not proven**: try one frame with
`web.snapshot` first, and report a refusal rather than work around it.

## Fast paths

1. **Godot to frames** ([`recipe.sh`](recipe.sh)): send the project as inputs under `proj/` (a `project.godot` with
   `renderer/rendering_method="gl_compatibility"`, a scene, a script). `sandbox.run {runtime: "bash", entry:
   "recipe.sh", argv: ["120", "30"]}` imports it, then runs `xvfb-run -a godot --path proj --rendering-driver opengl3
   --write-movie <absolute>/f.png --fixed-fps 30 --quit-after 120`. Movie Maker steps by `--fixed-fps`, so frame
   n is time n / 30 whatever the machine does: that is the determinism you need. Use an absolute `--write-movie`
   path: a relative one is read against the project folder. The recipe encodes `out/film.webm` from the PNGs and
   keeps the WAV Godot wrote beside them.
2. **Physics baked, then drawn** ([`bake.mjs`](bake.mjs)): run the engine once in `node`, step it a fixed number of
   times, write every step's positions (the start pose first) to `out/bake.js` as `window.BAKE = {...}`, load it with a script tag (a `fetch` is async and fails the timefunc `network` rule), and let the page index that array by frame, clamped to its last entry. This is
   timefunc rule 3 (never carry state between frames) and needs no engine in the page. Rapier at its default
   step is 60 steps a second; the image build ran 120 steps twice and got the same height both times, which is the
   repeatability to check again here.
3. **A 2D engine in a page**: stop its own loop and advance it from the frame number. Phaser: `game.loop.stop()`, then
   `game.step(t, dt)` with `t` from a fixed clock. PixiJS: `autoStart: false` in `app.init`, then `app.render()`
   for frame n. PlayCanvas: `app.autoRender = false`, then `app.update(1 / 30)`, `app.frameStart()`, `app.render()`, `app.frameEnd()` (the image check did exactly this) for frame n.

## Mistakes people make

- **Letting an engine run on real time.** KAPLAY starts its own animation-frame loop on the wall clock, so a capture
  needs a time shim written by you; prefer Phaser, PixiJS or PlayCanvas when you can choose. A page whose two
  snapshots at the same `at` differ is on the wall clock: fix that before any capture.
- **Reading physics by playing it.** `world.step()` called from a draw loop depends on how often the page draws. Bake
  it, or step from frame 0 to frame n inside the draw function at a fixed step.
- **A relative Godot movie path**, or a project that was never imported (`godot --headless --path proj --import`
  first, or the first run draws nothing).
- **Choosing another Godot renderer.** The image checked only the Compatibility renderer (`gl_compatibility`) under
  Xvfb, and no GPU is offered for Godot, so do not set another.

## Prove it

- Same inputs twice give the same frames: compare two PNGs at one frame number (the image check counted distinct
  frames: more than half of 60 must differ, and none may be tiny or blank).
- Frame count: `ffprobe` the encoded film and compare to `--quit-after`.
- Godot's WAV length against frames divided by fps (the image check allowed 0.2 s).
- For a bake, print the final resting height; the image check wanted a dropped ball to rest between 0 and 1.
- Cost the repository states: Godot under Xvfb 0.264 CPU seconds a 1280 by 720 frame on amd64; Rapier 0.0035 CPU
  seconds a step with 1000 balls; Phaser 0.32, PixiJS 0.212 and PlayCanvas 0.473 CPU seconds a page frame.

## Cannot do

No game logic that waits for a person's input, no networked play, no export of a standalone game, no GPU rendering.
Godot cannot render here without `xvfb-run`, and its audio is what the project plays, not a mix.

## Do not

- Do not leave a menu, a counter or a debug overlay on any frame.
- Do not run an engine you have not checked for a fixed clock: seek order is not play order.
- Do not claim a physics scene is accurate: it is repeatable, which is all the build checked.
