# Field notes for render-studio-grade-deliver

Notes in our own words from published guides and skills, one section a source (all listed in `SOURCES.md`). Operation names were checked against this release; a name marked "proposed" does not exist. A tool named here that the skill does not teach is not installed: verify before relying on it.

### scenario-labs/skills/skills/scenario-video-color-grade/SKILL.md (MIT)

What it teaches that we lack: a grade as a recipe file the agent writes, measures and tunes, with a hard split between two kinds of step.

1. Per-pixel colour steps (exposure, balance, curves, saturation, hue moves, a Reinhard match in CIE Lab against a measured reference) are baked into one 33-point `.cube`. Anything that depends on position (relight, keyed or masked selective colour, vignette, grain, halation) runs per frame before or after the LUT and is never baked.
2. Look at the source first: probe it, pull three or four frames from different moments, and write down whether it is log (milky, flat), normal or already graded, the light direction and the colours of the key objects. A look tuned on a soft source needs its saturation and contrast cut by about a third on a contrasty one.
3. Keep looks as data: one `looks.json` entry per look holding a name, the baked `ops`, and optional `relight`, `selective`, `vignette`, `grain`. Render every candidate look on one frame into a labelled grid, choose there, then render the clip.
4. Three inspection calls before any selective move: a pixel-coordinate grid over the frame, percentiles of hue, saturation and brightness inside named rectangles, and a red overlay of what a key keeps with blob sizes.
5. The clip keeps frame count and timing, so a seamless loop stays seamless; audio is copied.

Where it sits in the loop: define the look (the grid of candidates), write source (`looks.json`), render, judge and compare.
Mapping: `sandbox.run` writes the LUT and grid; `image.segment` or `video.segment` supplies masks for selective colour; `video.relight` covers the relight step; `video.grade_match` stays the learned match and this recipe is the editable one beside it.
Does not transfer: their hosted LUT preset models (about 150 presets, cannot take a custom `.cube`); their log decode reads S-Log3 only.
Pitfall they record: a tool that returns MPEG-4 Part 2 must be re-encoded; check with `media.probe` after every grade.

### isaacrowntree/color-grade-ai/SKILL.md (MIT; also mirrored as VisualxIntelligence/motion-tools-and-skills color-grade)

What it teaches: correction by measurement in a closed loop, with stated targets, instead of a correction chosen by eye.

1. Say first whether the frame is log or display-referred. Every target assumes display-referred Rec.709; a log frame gets its conversion LUT before anything is measured. Matching a log frame to a Rec.709 frame is refused: that is a missing conversion, not a grade.
2. Measure, then fit by applying a candidate and re-measuring, keeping only what closes the gap. Targets: luminance median about 0.45 and range about 0.85 from histogram percentiles; white balance from Shades of Gray (Minkowski p=6) blended with White Patch, gains near 1.0; skin hue about 20 degrees on the skin locus in YCbCr; black point under 0.02 from the bottom 5 percent; saturation by the Hasler-Süsstrunk colourfulness measure with no target, acting only outside 25 to 95.
3. For a clip, fit one correction over about 12 sampled frames, not one frame.
4. A preset is an ordered pipeline of named steps in a YAML file (`exposure`, `highlight_protect`, `black_crush`, `hue_desat`, `skin_correction`, `rgb_rebalance`, `global_sat` and others); a new look is a new entry, not new code. Several presets at strengths bake into one LUT (`name@0.8 name@0.3`), optionally with the conversion LUT in front.
5. Preview at a 17-point grid (about 30 ms), export at 33.

Where it sits: judge and compare (the measurements are the judge), then write source.
Mapping: these targets extend checks G01 to G05 in `grade.py`; the region statistics are what `measure.visual` should return for a rectangle.
Does not transfer: the Ruby generators and the browser preview; presets tuned for stage lighting are examples, not defaults.

```yaml
# from isaacrowntree/color-grade-ai (MIT): chain baked into one LUT
studio_film: film_contrast@0.6 warm_shift@0.2 sat_reduce@0.3 black_crush@0.4
```

### palmier-io/palmier-skills/skills/color-grading/SKILL.md (Apache-2.0)

What it teaches: the colourist's order as a checklist with a measurement before and after, and a film look built without a LUT.

1. Order: read scopes; normalise exposure and white balance to neutral; set black and white points, contrast, saturation; match each shot to the hero; secondaries by hue; the look last; read scopes again. A look over a cast bakes the cast in.
2. Shot matching: grade the hero fully, then for each other shot measure the gap to the hero and nudge until it closes.
3. Hue landmarks for secondaries: 0 red, 30 orange and skin, 60 yellow, 120 green, 180 cyan, 210 sky, 240 blue, 300 magenta; one hue target covers about plus or minus 22 degrees. Prefer vibrance to saturation when skin is in frame.
4. Film look by hand, in order: tone curve with a lifted toe and a rolled shoulder (film never reaches pure black or clips white); per-channel crosstalk (lift the blue toe and pull its shoulder for teal shadows and warm highlights); split tone; saturation by hue; small hue rotations of 8 degrees or less.

Where it sits: judge and compare, add complexity (the look comes only after neutral).
Mapping: the same order belongs at the top of `render-studio-grade-deliver`; the curve points are parameters for a `curves` step in the recipe LUT.
Does not transfer: their `apply_color` and `inspect_color` tools.

```json
// from palmier-io/palmier-skills (Apache-2.0): print-film style starting points on a normalised clip
{"look":"2383-like","contrast":1.25,"saturation":1.15,"shadowsHue":195,"shadowsAmount":0.12,"highsHue":40,"highsAmount":0.12,"masterCurve":[[0,0.02],[0.25,0.21],[0.75,0.83],[1,0.98]]}
{"look":"bleach bypass","contrast":1.35,"saturation":0.55,"masterCurve":[[0,0.0],[0.2,0.13],[0.8,0.9],[1,1.0]]}
```

### damionrashford/media-os/skills/ffmpeg-lut-grade/SKILL.md (MIT)

What it teaches: which FFmpeg filter fits which asset, and the order of a filter grade.

1. `.cube` or `.3dl`: `lut3d=file=...:interp=tetrahedral`. One-dimensional `.cube`: `lut1d`. Hald image: `haldclut=interp=tetrahedral` with the Hald as second input; an ungraded Hald identity is a no-op, so confirm it is the graded one. Zone tint: `colorbalance`. One colour family: `selectivecolor`. Points: `colorlevels`. BT.601 tagged as BT.709: `colormatrix=bt601:bt709`.
2. Grading does not commute. Order from coarse to fine: convert to RGB (or linear through `zscale`), exposure and contrast, balance, selective moves, the LUT, then output format.
3. Verify with `vectorscope` and `waveform`; skin sits on the line at about 10 to 11 o'clock.

Where it sits: look up (tool choice), render.
Mapping: `sandbox.run` for `lut3d`, `lut1d`, `haldclut`, `colorbalance`, `selectivecolor`, `colorlevels` and `curves`; the `ffmpeg.run` allowlist (read in `worker/ops_gpu.py`) has `colorspace`, `zscale`, `colormatrix`, `eq`, `hue` and `colorchannelmixer` only. Putting `lut3d`, `haldclut`, `colorbalance`, `selectivecolor`, `colorlevels`, `curves`, `signalstats` and `noise` on the allowlist would remove most sandbox use in this lane.
Does not transfer: `ffplay` scopes (no display); render the scope to a frame or read `signalstats` numbers.

### jenkinsm13/resolve-mcp/skills/color-assist and match-reference (MIT)

What it teaches: how a model should look at a frame before it judges colour.

1. Convert the exported frame to sRGB before the model reads it, whatever the project space (HDR, P3, ACES); judge only that copy.
2. Checklist in this order: exposure (crushed shadows, clipped highlights, subject midtone), white balance (cast, skin, whites), contrast (flat, milky, crushed), saturation (problem colours).
3. Change the grade as CDL values (slope, offset, power, saturation) on one node, re-export, look again, and reset that node if it got worse.
4. For a reference match, export both frames to sRGB and compare side by side.

Where it sits: judge and compare.
Mapping: `video.frames` then `image.convert` to sRGB before any visual judgement; the CDL per source group is what `grade.py` already fits.
Does not transfer: the Resolve node tools.

### calesthio/generative-media-skills color-grading-finishing SKILL.md (MIT)

What it teaches that we lack: how to match and repair generated shots, which no camera unifies.

1. Match by continuity at the cut, in this priority: no unintended jump of exposure, white balance or saturation at the cut; faces and products match before backgrounds; scene logic may differ on purpose (a sunset is warmer than an office); overlay and brand colours stay fixed across graded footage.
2. Flicker inside a shot is a different fault from mismatch between shots: judge it in playback or on a frame series, never on one still.
3. Artefacts to look for before grading: hue shifts frame to frame in faces, skies, walls and product surfaces; flicker in hair, fabric, foliage, water and screens; colour crawl around edges, hands, logos and text; banding in gradients; plastic skin; a subject lit warm on a cold background; a product colour that drifts between shots.
4. Repair choice: regenerate when the fault is semantic or runs through the clip; replace a section with a still, crop or other angle; deflicker, denoise or deband when the fault is technical; isolate a secondary for product or skin; reduce the look when the grade amplifies the fault. A broken shot is not graded into acceptance.

Where it sits: judge and compare, before and after the grade.
Mapping: per-frame statistics over a region (mean hue and saturation series) through `video.frames` and `measure.visual` give the flicker number; `video.segment` isolates product or skin; `video.grade_match` or the recipe LUT does the match at the cut.
