---
name: glitch-crt-and-y2k-screen
title: Glitch, CRT and Y2K screen
description: Pictures that look as if they pass through an old or broken video device: tube monitors, tape, bad compression and early-2000s screens.
aliases: glitch effect, crt effect, vhs effect, vhs look, scanlines, datamosh, pixel sort, vaporwave, y2k aesthetic, analog horror, old tv look, retro screen, rgb split, 故障艺术, 显像管效果, 录像带效果
not: The faults of photographic film belong to Analog film and archive.
---

# Glitch, CRT and Y2K screen

Pictures that look as if they pass through an old or broken video device: tube monitors, tape, bad compression and early-2000s screens. It is a layer put over any render or footage, plus a small set of shapes and type for the Y2K variant.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Analog horror broadcast.** VHS stack plus plain block type, 1 to 5 frames a second text cards, hum and tone, hard cuts to static, low saturation. Also called emergency broadcast, found tape, local 58 style. Differs by: VHS stack at higher strength; saturation 0.6; Plain block type on flat colour cards, held 2 to 5 seconds; Hard cuts to static of 3 to 8 frames; 1 kHz tone or hum. Route: Today: `web.capture` > `glsl.render` > `ffmpeg.run`. Tell it apart by: Text cards legible for at least 2 seconds each; Static bursts under 10 frames; Audio has a steady tone or hum under -20 dB.
- **CRT monitor.** Scan lines at 240 or 480 rows, RGB mask, barrel curve 0.05 to 0.12, glow radius 4 to 8 px, vignette. Also called old tv effect, scanlines, tube tv. Differs by: Scan lines at 240 or 480 rows, darkening 20 to 40 percent; Barrel curve 0.05 to 0.12, RGB mask, glow radius 4 to 8 px, vignette; Refresh flicker under 3 percent. Route: Today: `glsl.render`. Tell it apart by: Scan-line period is a whole number of output pixels; Corners are darker and curved: corner brightness under 80 percent of centre; Bright areas bleed: glow visible 4 px past edges.
- **Datamosh.** Motion from one clip dragging the pixels of another across a cut for 10 to 40 frames; blocks 8 to 16 px; no clean frames inside the effect. Also called pixel bleed, melting video, moshing. Differs by: Flow from clip B moves pixels of clip A for 10 to 40 frames after the cut; Blocks of 8 to 16 px; no refresh frame inside the effect; Optional bloom: repeat one flow field 5 to 20 times. Route: Today: optical flow and the warp in one `sandbox.run` script, then `ffmpeg.run`. Tell it apart by: No clean frame during the effect: every frame differs from both sources; Motion continues across the cut (flow direction steady); Effect ends on a clean frame.
- **Digital glitch burst.** Bursts of 2 to 6 frames: channel offset 4 to 20 px, slice displacement, block noise; clean frames between. Also called rgb split, glitch transition, signal error. Differs by: Bursts of 2 to 6 frames with channel offset 4 to 20 px, slice shifts, block noise; Clean frames between bursts; bursts on cuts or beats; Seed from the frame number. Route: Today: `glsl.render` or `web.capture`. Tell it apart by: Glitched frames under 15 percent of the clip; Brand text legible on at least 80 percent of frames; Two runs match frame for frame.
- **Pixel sort.** Rows or columns sorted by brightness inside a threshold band 0.25 to 0.8, giving long vertical or horizontal streaks. Also called sorted pixels, streak glitch. Differs by: Sort rows or columns by brightness inside a threshold band 0.25 to 0.8; Streak length capped at 20 to 40 percent of the frame; Animate the thresholds, not the image. Route: Today: `sandbox.run` (NumPy) or `glsl.render`. Tell it apart by: Streaks run in one axis only; Unsorted regions are untouched pixel for pixel; Subject outline still readable.
- **Vaporwave.** Pink to cyan gradient, wire grid floor scrolling to a horizon sun with bars, slight chroma shift; little damage. Also called retro sun grid, synthwave loop, aesthetic. Differs by: Gradient pink to cyan; grid floor scrolling toward a horizon sun with bars; Chroma shift 1 to 2 px; little other damage; Loop on the grid period. Route: Today: `glsl.render`. Tell it apart by: Loop closes: first and last frames match; Two dominant hues, pink and cyan; Horizon line fixed.
- **VHS tape.** Chroma blurred 2 to 4 px and shifted, tracking band at the bottom, head-switch noise, 4:3 frame, date stamp, soft luma. Also called vhs effect, camcorder look, tape filter. Differs by: Chroma blur 2 to 4 px and 1 to 2 px shift right; luma softened to about 240 lines; Tracking band of noise in the bottom 5 to 8 percent; head-switch tear on the last lines; 4:3 frame, date stamp in a tape font, slight saturation boost in reds. Route: Today: `ffmpeg.run` or `glsl.render`. Tell it apart by: Chroma is softer than luma: edge width in colour at least twice that in brightness; Noise band stays in the bottom tenth; Frame is 4:3 or pillarboxed.
- **Y2K and early-web graphics.** Chrome type, lens flares, star and blob shapes, low-resolution 480p softness, interlace lines, saturated blue and silver. Also called 2000s look, frutiger, old internet. Differs by: Chrome and bevel type, star and blob shapes, lens flares; Master at 480p then scale up; interlace lines; Blue, silver and acid green palette. Route: Today: `web.capture` > `ffmpeg.run`. Tell it apart by: Source resolution visibly low: edge width over 3 px at 1080p; Palette within the three named hue ranges for 70 percent of pixels; Type has bevel or chrome highlights.

## What makes it read

1. Low base resolution. The picture is made or reduced to 320 to 720 pixels wide and then scaled up with hard pixels before the screen effects go on.
2. Scanlines are tied to that low resolution: one dark line per source row, 25 to 40 percent darker, never a fine pattern at output resolution.
3. Glow spreads from bright areas only, in two or three sizes (tight, medium, wide), so white text blooms and dark areas stay dark.
4. Colour channels are offset sideways by 1 to 3 source pixels, more towards the frame edges.
5. Glitches are brief: 2 to 6 frames, on cuts or beats, covering under 10 percent of the running time. A constant glitch is noise.
6. Glitch displacement is horizontal. Tape and scan errors move rows sideways; vertical tearing looks wrong.
7. The frame has a shape: barrel curve of 2 to 5 percent, darker corners, sometimes a rounded bezel mask.
8. Colour is slightly wrong in one direction: lifted blacks (5 to 10 percent), a green or magenta cast, reduced saturation for tape, boosted for Y2K.

## Define the look first

- **Device**: CRT monitor, VHS, broken digital file or Y2K desktop. Default: CRT monitor.
- **Base resolution**: default 640 by 480 for 4:3, 640 by 360 for 16:9, 360 by 640 for vertical.
- **Aspect**: default keep the delivery aspect and curve the corners; use a 4:3 picture with black sides when the brief says "old TV".
- **Strength**: default subtle enough that text stays readable; strong only for stings under 5 seconds.
- **Glitch events**: default one per cut and one per 4 seconds, 3 frames each.
- **Palette**: default the source colours with blacks lifted to 6 percent and a 3 percent green cast.
- **Type**: default a pixel or monospaced font from the library for Y2K and terminal looks, at a size that is a whole multiple of the base pixel.

## Build it

### Cycles route

Model a monitor with a slightly convex screen, put the content on it as an emission texture (strength 2 to 5) and let real glow come from the compositor's Glare node (bloom or fog glow). Add scanlines as a texture multiplied into the emission. This gives real reflections on the glass and light on the desk, which a flat filter cannot.

### As a shader over any render

Feed the finished picture as a texture and apply, in this order:
1. **Curve the lookup**: move the coordinate away from the centre by 2 to 5 percent times the squared distance; draw black outside 0 to 1.
2. **Quantise** to the base resolution (floor the coordinate to the low grid) or sample with nearest filtering.
3. **Row jitter**: add a small horizontal offset per row from a hash of row and time, 0 to 1 source pixels normally, 10 to 40 during a glitch event.
4. **Channel split**: sample red at +d and blue at -d horizontally, d = 0.5 to 2 source pixels, growing with distance from the centre.
5. **Scanlines**: multiply by 1 - s times a squared sine of the source row, s = 0.25 to 0.4.
6. **Phosphor mask** (optional, close-ups only): tint every third output column red, green, blue at 10 to 20 percent strength.
7. **Glow**: add blurred copies of the bright part (threshold 0.6 to 0.7) at three radii, about 0.5, 2 and 6 percent of the frame width, weights 0.5, 0.35 and 0.25.
8. **Noise and flicker**: grain at 3 to 6 percent, and whole-frame brightness varying by 1 to 2 percent.
9. **Vignette**: darken corners by 15 to 30 percent.
One tutorial used the same order in After Effects: mosaic, slight blur, channel separation, scanline grid, curves lift, three stacked glows, lens bulge.

### With FFmpeg

The allowlist decides which filters run; test each on one frame first. The usual chain:
- Reduce and restore: `scale=640:-2:flags=neighbor`, later `scale=1920:-2:flags=neighbor`.
- Channel shift: `rgbashift=rh=-3:bh=3` or `chromashift`.
- Tape softness: blur chroma only (`gblur` with only the chroma planes selected; `boxblur` needs a GPL build of FFmpeg, which `ffmpeg.run` does not carry), radius 2 to 4.
- Noise: `noise=alls=8:allf=t`.
- Scanlines: blend with a generated line pattern (`geq` writing a darker value on odd rows) in multiply mode.
- Curve: `lenscorrection=k1=0.08:k2=0.02` (check the sign on one frame: the picture should bulge outward).
- Glow: split, blur one copy heavily (`gblur=sigma=20`), `blend=all_mode=screen:all_opacity=0.3`.
- Vignette: `vignette=PI/5`.
- VHS tracking band: crop a 20 to 40 pixel strip near the bottom, shift it sideways with `scroll` or an overlay offset, add strong noise to it.
- Frame hold glitch: repeat a frame for 2 to 4 frames with `loop` or by trimming and concatenating.

### Datamosh

Datamosh works by removing keyframes so motion vectors apply to the wrong picture. Encode both clips with a codec that uses few keyframes (MPEG-4 part 2 in AVI with a very long keyframe interval and no B-frames), drop the first keyframe of the second clip at the join, then re-encode the result to a normal file. This needs byte-level editing of the stream in `sandbox.run`; it is not a filter. A safer imitation: compute optical flow on clip B and use it to warp the last frame of clip A, feeding each output back as the next input. `video.flow_raft` gives that flow (SEA-RAFT, learned, sharp at edges) as `flow.npz` in source px; warp with it in `sandbox.run`, and push even the pixels whose `agrees` is 0, which is where the smear reads.

### Y2K interface in a page

- Build window frames, buttons and icons in HTML and SVG at the base resolution, then scale the page with `image-rendering: pixelated`.
- Chrome type: a vertical gradient with a sharp horizon line (light blue to white above, dark brown to tan below), a 1 px dark outline and a white inner highlight.
- Bubble buttons: a radial gradient, a white oval highlight in the top third at 60 percent opacity, a soft drop shadow.
- Put the CRT shader over the whole page as a final WebGL pass, or capture the page clean and run the shader as a second call.

### Notes that hold on every route

- Datamosh values from a tutorial transcript: encode with a group of pictures of 500 frames and zero B-frames, then delete every full reference frame after the first at the cut points. Duplicating the motion frames after a cut, instead of deleting, makes the picture bloom along the motion. An uncompressed source gives smaller blocks and a finer smear than an already compressed MP4. Source: https://www.youtube.com/watch?v=0XXyjNOMWhY. Not run here.
- The paying use is short branded pieces (logo stings, openers). Use the glitch in bursts of a few frames on cuts, with text readable between bursts; a constant effect is the most common fault of stock templates.
- Check for a branded piece: sample the frames between bursts and run `measure.layout` or a text read on them; the name must be legible on at least 80 percent of frames.

### Grade and finish

- **View transform:** None; work on display colours.
- **Contrast:** Raised: lift exposure, whites and contrast a little and raise blacks slightly, as a tube does.
- **Palette and saturation:** Slightly lower vibrance; tint shadows a little red and highlights a little blue. Y2K interfaces use saturated blues, chrome gradients and lime accents.
- **Texture and order:** Order: slight pixelation (mosaic), small blur (2 to 3 px), colour, vignette, then the screen structure: a line grid in overlay (vertical bars about 8 px, then horizontal scanlines), barrel curvature (subtle), subtle noise, subtle flicker with a seed, RGB channel offset of 1 to 3 px for glitches. Glitch hits last 2 to 6 frames.
- **Measure:** Scanline pitch constant and aligned to pixels; flicker amplitude under ±0.03; text still readable under the effect.
- **Apply with:** `glsl.render` (one pass), `sandbox.run` with FFmpeg (`lenscorrection`, `rgbashift`, `noise`), `web.capture` with CSS.

### Sound

- **Palette:** Broken digital sound: stutters, buffer repeats, bit-crushed bursts, data noise, dial-up tones, CRT whine at about 15.7 kHz and its power-on thump, static, tape-stop drops. Music: breakbeats, early-2000s trance pads, or a pop track chopped and repeated.
- **Tempo and rhythm:** 130 to 170 bpm. Glitches fall on sixteenth-note positions and on cuts, as accents, never continuously.
- **Mix and effects:** Build a glitch library first: run simple sources (a sine, any sample) through randomised granular, repeat and crush effects fully wet, record the output, then chop out the best 50 to 300 ms pieces and place those. -14 LUFS, hard and bright.
- **Made with:** `sound.patch` (granular, sample-hold, ring modulation), `sound.resample` (reverse, stutter by repeat), crush, tremolo and stutter as a numpy step in `sandbox.run` (`ffmpeg.run` admits none of those filters), `sound.design`, `mix.build`.

### Operations and skills used today

`glsl.render`, `ffmpeg.run`, `web.capture`, `svg.render`, `sandbox.run`, `image.pixel_clean`, `image.edit`, `measure.cuts`, `blender.render`; library fonts (102) and shaders.

### Worked source

A first-test source for this style is in `examples/common/grid/glitch-crt-and-y2k-screen/` (written from reading, not run).

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "A test card seen through a CRT: scan lines, channel split, curve and a moving bar, two seconds.",
  "style": "Glitch, CRT and Y2K screen",
  "checks": [
    "60 frames at 512 by 384",
    "two runs give identical frames",
    "frame 1 and frame 30 differ"
  ],
  "op": "glsl.render",
  "params": {
    "shader": "src/crt.frag",
    "width": 512,
    "height": 384,
    "seconds": 2,
    "fps": 30
  },
  "sources": [
    "src/look.md",
    "src/crt.frag"
  ]
}
```

- `src/look.md`: the look brief.
- `src/crt.frag`: one fragment shader: a generated test card, the lookup curved by 3 percent, quantised to 320 columns, red and blue sampled 1 source pixel apart, scan lines 30 percent dark on source rows, noise seeded from the frame number, a vignette.

**Pull.** `glsl.render` with the recipe's parameters writes `out/shader.mp4`.
**Judge first.** `media.verify`; `measure.visual` between two runs (equal) and between frames 1 and 30 (different); a zoomed still shows one dark line per source row.
**Worked source.** `examples/common/grid/glitch-crt-and-y2k-screen/` holds a written, unrun version of these files; copy them into the world at the paths above.

## Motion

- Source animation on twos or threes (12 or 8 pictures a second inside a 24 or 30 fps file) suits low-resolution content; the screen layer itself runs on ones.
- Interlacing: for a strong tape look, show odd rows from frame n and even rows from frame n+1 during fast motion.
- Glitch bursts: 2 to 6 frames, placed on cuts and beats. Rolling bar: one dim horizontal band travelling up the frame every 3 to 6 seconds.
- Camera: locked, as if filming a screen. A slow push-in on a 3D monitor is the one move that fits.
- Y2K interface motion is stepped and instant: windows pop open in 2 to 4 frames, cursors move in straight lines.

## Production

This style follows the `motion-graphics` production pipeline (lead skill `render-box-title-and-logo-sting`). The stages below change in this style; the rest run as that pipeline says: `brief`, `copy`, `storyboard`, `animatic`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `style-frames` | Decide which failure is shown: tube, signal, codec or interface. | `glsl.render`, `measure.layout` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `animation` | - Source animation on twos or threes (12 or 8 pictures a second inside a 24 or 30 fps file) suits low-resolution content; the screen layer itself runs on ones. | `image.datamosh`, `glsl.render` | `measure.visual`: consecutive frames inside a hold compare the same (expect same) and change at each hold's end, at the cadence ... |
| `sound` | Tempo and rhythm: 130 to 170 bpm. Glitches fall on sixteenth-note positions and on cuts, as accents, never continuously. | `sound.patch`, `sound.resample`, `sandbox.run`, `ffmpeg.run` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `deliver` | View transform: None; work on display colours. | `measure.visual`, `glsl.render`, `sandbox.run`, `web.capture` | `measure.visual`: same seed reproduces frames (`measure.visual`) |

## Loop

**Look brief.** Glitch, CRT and Y2K screen adds these lines to `src/look.md`, each with a value: device, base resolution, aspect, strength, glitch events, palette, type. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes glitch, crt and y2k screen look right"}`; `docs_list {q: "what goes wrong with glitch, crt and y2k screen"}`; `docs_list {q: "how do I check glitch, crt and y2k screen is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): **Scanline period**: a vertical frequency peak at the source row count, not at output resolution; **Readability**: run OCR (tesseract in `sandbox.run`) on frames with text; the words must still be read outside glitch bursts; **Glitch share**: frames whose difference from the clean version is above a threshold are under 10 percent of the total. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: **Scanline period**: a vertical frequency peak at the source row count, not at output resolution · 2 the full palette, line and light on that still, check: **Readability**: run OCR (tesseract in `sandbox.run`) on frames with text; the words must still be read outside glitch bursts · 3 motion at the look's own cadence (lookup), check: **Glitch share**: frames whose difference from the clean version is above a threshold are under 10 percent of the total · 4 texture, grade and finish (lookup), check: **Moiré**: scale a test frame to the delivery sizes (1080 and 720 wide) and check that scanlines do not beat into wide bands; every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
Measure on the render:
- **Scanline period**: a vertical frequency peak at the source row count, not at output resolution.
- **Readability**: run OCR (tesseract in `sandbox.run`) on frames with text; the words must still be read outside glitch bursts.
- **Glitch share**: frames whose difference from the clean version is above a threshold are under 10 percent of the total.
- **Moiré**: scale a test frame to the delivery sizes (1080 and 720 wide) and check that scanlines do not beat into wide bands.
- **Black level**: darkest region between 4 and 10 percent, not zero.

Common failures:
1. Scanlines drawn at output resolution, which shimmer after platform compression. Fix: tie them to the base rows and keep at least 3 output pixels per line pair.
2. Effects stacked in the wrong order (glow before scanlines makes lines glow). Fix: follow the order above; glow comes after the lines and split.
3. Glitch on all the time. Fix: schedule bursts from the cut list.

## Not available yet

- pmndrs postprocessing: ready glitch, scanline, chromatic aberration, noise and bloom passes for Three.js pages.
- libretro GLSL shader collection: reference CRT shaders, each file under its own licence, to be taken one by one.
- G'MIC: a command-line filter set with ready analogue and glitch filters (check the licence of each filter family before shipping).
- SEA-RAFT: optical flow for the datamosh imitation and for slit-scan warps.
- Kornia: differentiable image filters when the chain must run on a GPU in Python.
- For the CRT monitor sub-look: libretro glsl-shaders.
- For the Datamosh sub-look: SEA-RAFT.
- For the Digital glitch burst sub-look: pmndrs postprocessing.
- For the grade: libretro GLSL shader collection (licence unclear per shader, watch only; write the scanline and mask maths ourselves).

Not verified for this page:

- Every FFmpeg filter named here is in the FFmpeg filter reference and none needs a GPL build (checked; `boxblur` was replaced). The allowlist itself is not published in the operation's row, so one call settles which of them it admits.
- The datamosh byte-editing route is described from general knowledge of the technique and was not run.
- Shader values come from an After Effects tutorial and common CRT shaders, converted by estimate.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: Values come from an editor tutorial; pixel sizes assume 1080p. Nothing was rendered.
- Sound: tutorial transcript (process fully wet, record, chop the best pieces). Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From dmitrykurash/vhs-productions (MIT, 157 stars; README read, its own `filters.md` and `filters.json` not).**
- 69 browser filters for analogue video, each built as a model of the machine that made the fault, stacked in order; groups include tape (softness, colour lag, tracking band, head switch), picture tube, video-synth, and lens and print (RGB split, chromatic aberration, bloom, grain, dust, light leaks). Looks are a stack plus settings in a URL, for example softness 1.5, tape 0.6, tracking 0.25.
- Agent loop: **define the look** (name the machine: which tape, which tube), **write source** (one pass a fault), **add complexity** (add faults along the signal path until it matches).
- Does not transfer: its editor.

**From https://www.youtube.com/watch?v=bbv9ILqdC4k (cited; nothing copied).**
- **What it teaches**: The order of a CRT look, from an editor tutorial with its values. Pelle Sjöberg, 689k views.
  1. Mosaic to about 350 blocks across, then a slight blur (about 3 px) and a sharpen.
  2. Work at 720 x 480 and 20 frames a second.
  3. A black grid over the picture, cells 2 px wide and 4 px high with a 1 px line, hard-light blended: the phosphor mask.
  4. A barrel bulge, a small contrast S-curve, a vignette.
  5. Three glows stacked, each wider: thresholds near 46%, 45% and 36%, the last with the largest radius and intensity 0.6 against 0.3.
  6. Scale up to crop the bulged edges.
- **Operations**: one `glsl.render` pass over the clip (grid, barrel, vignette, curve, glow from blurred copies). `ffmpeg.run` can do only the resize, the frame rate and a `gblur`.
- **Agent loop**: define the look, write source (one shader), judge (a zoomed still shows the grid and a bright edge that blooms).
- **Does not transfer**: the editor's effect names.

## Sources

- https://www.youtube.com/watch?v=bbv9ILqdC4k
- https://www.reddit.com/comments/1q1gl3k, https://www.reddit.com/comments/1t5fl3i, https://www.reddit.com/comments/1s1gi1y
- https://github.com/libretro/glsl-shaders, https://github.com/pmndrs/postprocessing
- Analog horror broadcast: https://www.youtube.com/watch?v=96zac2hmJjY
- Analog horror broadcast: https://www.youtube.com/watch?v=qwmeTxTjy6g
- CRT monitor: https://www.youtube.com/watch?v=bbv9ILqdC4k
- CRT monitor: https://www.youtube.com/watch?v=TnNHin_Jif8
- Datamosh: https://www.youtube.com/watch?v=tYytVzbPky8
- Datamosh: https://www.youtube.com/watch?v=UKmhWnFnlh4
- Digital glitch burst: https://www.youtube.com/watch?v=VNiBOwxjGYc
- Digital glitch burst: https://www.youtube.com/watch?v=bbv9ILqdC4k
- Pixel sort: https://www.youtube.com/watch?v=HMmmBDRy-jE
- Pixel sort: https://www.youtube.com/watch?v=JUDYkxU6J0o
- Vaporwave: https://www.youtube.com/watch?v=ne5F9tlb_Q0
- Vaporwave: https://www.youtube.com/watch?v=F8hUxRnDfoA
- VHS tape: https://www.youtube.com/watch?v=V-AmcFucl6E
- VHS tape: https://www.youtube.com/watch?v=7hZkyp5vmMc
- Y2K and early-web graphics: https://www.youtube.com/watch?v=RBYdPnqnie0
- Y2K and early-web graphics: https://www.youtube.com/watch?v=aOilZeaChrw
- Grade: https://www.youtube.com/watch?v=VNiBOwxjGYc
- Sound: https://www.youtube.com/watch?v=782EX91rC0o
- **Practice restated from** https://www.youtube.com/watch?v=bbv9ILqdC4k (cited; nothing copied)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `glsl.render` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/crt.frag`) once · search: "Glitch, CRT and Y2K screen", "glitch effect", "world.render.json"
2. **Fix the look** (write device, base resolution, aspect, strength, glitch events, palette, type to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `glsl.render` · world `world_change` · check: **Scanline period**: a vertical frequency peak at the source row count, not at output resolution · search: "crt effect", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `glsl.render` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "CRT monitor", "VHS tape"
4. **Lay out the assembly** (split `src/crt.frag` into three fenced blocks, one per part, a blank line above and below each fence, each a pass-through) · ops `glsl.render` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "merged by lines"
5. **Build picture** on its own branch (its block of `src/crt.frag`: the picture function; rendered alone with the trunk's op and params) · ops `glsl.render` · world `world_branch`, `world_change` · check: **Readability**: run OCR (tesseract in `sandbox.run`) on frames with text; the words must still be read outside glitch bursts · search: "glitch picture"
6. **Build scan** on its own branch (its block of `src/crt.frag`: scanlines and mask function; rendered alone with the trunk's op and params) · ops `glsl.render` · world `world_branch`, `world_change` · check: **Readability**: run OCR (tesseract in `sandbox.run`) on frames with text; the words must still be read outside glitch bursts · search: "glitch scan"
7. **Build noise** on its own branch (its block of `src/crt.frag`: noise and roll function; rendered alone with the trunk's op and params) · ops `glsl.render` · world `world_branch`, `world_change` · check: **Readability**: run OCR (tesseract in `sandbox.run`) on frames with text; the words must still be read outside glitch bursts · search: "glitch noise"
8. **Assemble** (Assemble by merge below) · ops `glsl.render` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `ffmpeg.run`, `measure.cuts` · world `world_change` · check: every item under Checks, legible text included · search: "Glitch, CRT and Y2K screen grade", "Glitch, CRT and Y2K screen sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`picture` builds its block of `src/crt.frag`; `scan` builds its block of `src/crt.frag`; `noise` builds its block of `src/crt.frag` · merge order: picture, then scan, then noise, the order of the passes in `main`; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: each function sits between comment fences with a blank line around it; `main` is trunk's and calls them in order; a clash inside one function is `take_ours` or `take_theirs` by the render. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the CRT monitor sub-look's values into `src/look.md`, take-b the VHS tape values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
- https://github.com/princeton-vl/SEA-RAFT (SEA-RAFT, BSD-3-Clause): the learned optical flow behind `video.flow_raft`
