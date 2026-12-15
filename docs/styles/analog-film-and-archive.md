---
name: analog-film-and-archive
title: Analog film and archive
description: The picture looks photographed on film or recovered from an old recording: a stock's colour, halation, grain, gate weave and, for archive, damage.
aliases: film look, film grain, 35mm look, 16mm look, super 8, halation, film emulation, kodak look, vintage film, old footage look, archive footage, newsreel, film burn, 胶片感, 胶片质感, 老电影
not: Video tape and tube-screen faults belong to Glitch, CRT and Y2K screen.
---

# Analog film and archive

The picture looks photographed on film or recovered from an old recording: a named stock's colour, halation, grain, gate weave and, for archive, damage. Clean computer pictures read as too perfect; this style adds the faults of a physical medium in the order the medium adds them.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **16mm documentary.** Coarser grain than 35mm (6 to 8), 1.37:1 or 1.66:1 frame, mild weave of 1 px, slightly lifted blacks, natural colour. Also called 16mm look, indie film grain. Differs by: Grain 6 to 8, coarser than 35mm; Frame 1.37:1 or 1.66:1; Weave about 1 px; blacks lifted to 0.03 to 0.05; Natural colour: LUT strength 0.5 to 0.7. Route: Today: footage or render > `sandbox.run` (lut3d, noise, crop). Tell it apart by: Aspect 1.37 or 1.66; Grain energy above the 35mm setting and below Super 8; Offset about 1 px peak.
- **35mm cinema emulation.** Negative-and-print stock LUT, halation at threshold 0.8 and strength 0.2, fine grain of 4 to 6, weave under 0.5 px; clean and stable. Also called film emulation, print film look. Differs by: Negative and print stock LUT at strength 0.7 to 1.0 on display-referred frames; Halation threshold 0.8, strength 0.2, radius 0.5 % of width; Grain 4 to 6, mid-tone weighted; Weave under 0.5 px; no dust. Route: Today: `blender.render` or footage > `sandbox.run` (lut3d, halation, noise); From 3D: render with view transform "AgX" on either engine, then the stock LUT. Tell it apart by: No visible weave: offset under 0.5 px; Grain energy highest in mid-tones; Highlights under 0.97 with red-orange fringe only around them.
- **Faded colour print.** Colour-print fade: lifted blacks to 0.06, magenta or yellow cast, saturation 0.6 to 0.8, soft contrast; stills and slow pans. Also called 70s photo, vintage Kodachrome. Differs by: Blacks lifted to 0.06; saturation 0.6 to 0.8 with `hue=s=0.7`; `colorbalance` toward magenta or yellow in shadows; Soft contrast with `curves`; Stills and slow pans; no weave. Route: Today: any render > `sandbox.run` (curves, colorbalance, hue=s=0.7, noise). Tell it apart by: Black level 0.05 to 0.08; Mean saturation 0.6 to 0.8 of the source; Shadow hue shifted toward the declared cast.
- **Film damage and leader.** Damage as the subject: countdown leader, burns, sprocket holes visible, emulsion scratches, used for transitions and idents. Also called film burn, countdown leader, dust and scratches. Differs by: Countdown leader 8 to 2 with sweep, 24 fps; Burn: bright orange bloom growing over 4 to 8 frames to white; Sprocket holes visible on one side when used as a frame; Delivered also as overlay clips for screen blend. Route: Today: `web.capture` or `glsl.render` (procedural damage) > `sandbox.run` (screen blend). Tell it apart by: Overlay clips are black where empty (screen-blend safe); Burn reaches clip level for at most 8 frames; Leader digits read back in order.
- **Halation and bloom only.** A clean digital image with only the red-orange highlight glow added: blur radius 0.5 to 1 % of width around highlights above 0.8. Also called film glow, red halation. Differs by: Highlights above 0.8 isolated with `curves`, blurred with `gblur` at 0.5 to 1 % of width; Tint red-orange with `colorchannelmixer`; add back with `blend` screen at 0.15 to 0.35; No grain, no weave, no LUT; Strength lower on faces. Route: Today: any render > `sandbox.run` (threshold, gblur, tint, screen blend). Tell it apart by: Pixels below luma 0.5 change by under 1 %; Glow hue between 0 and 40 degrees; No added noise.
- **Silent-era and newsreel.** Black and white or sepia at 16 to 18 fps, flicker of ±0.03 exposure, scratches, dust, jump splices and an iris or rounded frame. Also called old film effect, 1920s footage. Differs by: `hue=s=0` or sepia; 16 to 18 fps; Flicker by per-frame `exposure` of plus or minus 0.03, seeded; Scratches: 1 px vertical lines wandering; dust: dark specks for one frame each; Rounded frame or iris; jump splices every 5 to 10 s. Route: Today: any render > `sandbox.run` (hue=s=0, exposure per frame, overlays, fps). Tell it apart by: Mean chroma under 0.03 or one sepia hue; Frame luma varies by 0.02 to 0.04 between frames; Frame rate 16 to 18.
- **Super 8 home movie.** 4:3 frame with rounded gate, 18 fps, strong weave of 2 to 4 px, heavy grain, warm cast, light leaks and soft focus at edges. Also called 8mm look, home movie. Differs by: `fps=18`, 4:3 crop with rounded gate corners of 3 to 5 % radius; Weave 2 to 4 px at 1 to 2 Hz; grain 8 to 12; Warm cast and lifted blacks (0.05); edge softness by a blurred vignette; Light leaks: orange-red screen overlays for 6 to 12 frames, seeded. Route: Today: any render > `sandbox.run` (fps=18, crop, weave, noise, leaks) > `media.transcode`. Tell it apart by: Frame rate 18; Aspect 4:3 with dark rounded corners; Frame-to-frame offset 2 to 4 px peak.

## What makes it read

1. Highlights roll off; nothing clips flat. The top stop compresses, and the 99.9th percentile sits below 0.97.
2. Halation is red-orange and local: a tight ring (about 0.3 % of frame width) plus a faint wide scatter (1.5 to 3 %) around the brightest edges only.
3. Grain is in the picture, not on it: strongest in mid-tones, weaker in deep black and bright white, different every frame, sized relative to frame height (35 mm about 1/1000 of height, 16 mm 1/500, Super 8 1/250).
4. Order is fixed: grade, then mid-tone detail, halation, diffusion, blur, sharpen, vignette, grain last.
5. Gate weave: the whole frame drifts 0.05 to 0.15 % of width at about 1 to 3 Hz (Super 8 up to 0.5 %).
6. Blacks are lifted and tinted slightly (0.02 to 0.04), never pure digital zero for print looks.
7. Frame rate and shape match the format: 24 fps for 35 and 16 mm, 18 fps for Super 8, with the right aspect ratio.
8. Faults are sparse and irregular: a scratch lasts 1 to 3 frames or stays as one vertical line; dust is 0 to 3 specks a frame.

## Define the look first

- Format: default 35 mm negative printed to a print stock, 24 fps, 1.85:1.
- Stock: default a 500T-type tungsten negative for night and interiors, a 250D-type for day; name the stock pair in `look/film.json`.
- Strengths: default halation 0.25, grain 0.35, weave 0.08 % of width, on 0 to 1 scales.
- Damage: default none; archive pieces declare dust, scratches, flicker and fade separately.
- Colour: default the stock's own; for faded archive, shift to magenta with saturation 0.6.
- Camera: default handheld drift only if the brief asks.
- Seeds: every random effect has its own fixed seed, recorded.

## Build it

### Cycles route

Render through AgX, then do the film steps in the compositor in the same order: Glare node (Fog Glow, threshold 1.0, size 7) tinted red-orange through a Mix node for halation; Lens Distortion (dispersion 0.01) for fringe; Blur for diffusion; Ellipse mask for vignette; a noise texture keyed per frame, blurred to grain size and mixed with Overlay through a luma-shaped factor. A scene's own compositor is kept by `blender.render`.

### On any finished frames

Work on display-referred frames after the grade. `lut3d` is not on the `ffmpeg.run` allowlist, so apply LUTs in a `sandbox.run` bash entry.
1. Stock: `lut3d=file=stock.cube:interp=tetrahedral` with a negative-and-print LUT. Today no LUT is held in the library; bake one (see Toolkits).
2. Halation: `split` the frame; on the copy keep only highlights (`curves` with a threshold near 0.8), keep the red channel at 1.0 and green at 0.35, blue 0.1 (`colorchannelmixer`), `gblur=sigma=W*0.003`, and a second wider pass `gblur=sigma=W*0.02` at one third the strength; add back with `blend=all_mode=screen:all_opacity=0.25`. Compute on linear light when possible (`zscale` to linear, then back).
3. Diffusion: screen a `gblur=sigma=W*0.01` copy at 0.08 to 0.15.
4. Vignette: `vignette=angle=PI/5`.
5. Grain last: `noise=alls=8:allf=t+u:all_seed=7` on a mid-grey layer blurred to the grain size (`gblur=sigma=H/1000`), overlaid with a luma mask that peaks at 0.5; or a pre-rendered grain plate from the library composited with `blend=all_mode=overlay`.
6. Weave: `crop` or `rotate` with x and y offsets that follow two slow sines of different periods (for example `x=W*0.0008*sin(2*PI*t*1.3)`), then scale back to fill.
7. Super 8: `fps=18`, `crop` to 4:3, round the corners with a mask, raise grain to 0.6 and weave to 0.4 %, add a light leak (an orange gradient screened for 6 to 12 frames at a splice).
8. Archive damage: dust as random small dark specks per frame; a vertical scratch as a 1 px light line that wanders; flicker as an `exposure` value per frame following a seeded noise of ±0.03 (write the per-frame values with `sendcmd` or render in segments); fade with `colorbalance` toward magenta and `hue=s=0.6`.

### In a page or shader

One fragment pass after the scene: threshold and blur for halation (two radii), `hash(uv * res / grainSize + frame)` noise weighted by `4.0 * l * (1.0 - l)` for grain, a per-frame uv offset for weave. In HyperFrames pages, derive `frame` from the seek time so renders repeat.

### Grade and finish

- **View transform:** AgX for 3D sources, then a negative-and-print stock LUT on display-referred frames. One tone-map per source.
- **Contrast:** From the stock: soft shoulder, lifted and slightly tinted blacks (0.02 to 0.04), 99.9th percentile under 0.97.
- **Palette and saturation:** From the stock pair. Faded archive: saturation 0.6 and a magenta shift. Black-and-white stocks: choose a filter colour.
- **Texture and order:** Fixed order after the grade: mid-tone detail, halation (tight red-orange ring plus a wide faint scatter, subtle), diffusion, blur, sharpen, vignette, grain last (mid-tone weighted, new every frame). Then weave 0.05 to 0.15 % of width; damage only when declared.
- **Measure:** Grain energy highest in mid-tones; grain frame-to-frame correlation under 0.1; halation absent below luma 0.5; weave amplitude; clip limits.
- **Apply with:** `sandbox.run` (FFmpeg `lut3d`, `gblur`, `blend`, `noise`), `blender.render` compositor, `glsl.render`.

### Sound

- **Palette:** Old media as a sound: projector rattle, tape hiss, vinyl crackle, a 50 or 60 Hz hum, a splice pop. Music sounds recorded long ago: small jazz group, parlour piano, a string quartet, or lo-fi beats for the tape look.
- **Tempo and rhythm:** Any tempo of the period; lo-fi sits at 70 to 90 bpm with lazy swing.
- **Mix and effects:** Copy a reference: high-pass near 60 Hz and low-pass near 9 kHz (stronger for older media, 300 Hz to 4 kHz for a radio voice), add a noise layer of the chosen medium very quietly, add saturation, then slow pitch wobble (0.5 to 2 Hz, a few cents) and narrow the stereo. -16 LUFS; do not over-brighten.
- **Made with:** `ffmpeg.run` (`highpass`, `lowpass`, `equalizer`), pitch wobble and soft-clip saturation as a numpy step in `sandbox.run` or a Pure Data patch in `sound.patch` (`ffmpeg.run` admits no vibrato or exciter filter), `sound.design` (hiss, crackle, hum), `mix.build`. Library: incompetech period tracks.

### Operations and skills used today

`sandbox.run` (FFmpeg `lut3d`, Python), `blender.render` compositor, `glsl.render`, `video.grade_match` (match to a reference clip, colour only), `video.frames`, `media.probe`; library overlays for dust and leaks (check `library_search` family video, kind overlay).

### Worked source

A first-test source for this style is in `examples/common/grid/analog-film-and-archive/` (written from reading, not run).

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "A two-second test clip finished as film: halation, vignette and grain, beside the plain clip.",
  "style": "Analog film and archive",
  "checks": [
    "48 frames at 512 by 288",
    "the picture survives the finish",
    "glow appears only around highlights"
  ],
  "op": "sandbox.run",
  "params": {
    "runtime": "bash",
    "entry": "src/film.sh",
    "outputs": "declared",
    "paths": [
      "out/film.mp4",
      "out/plain.mp4"
    ]
  },
  "sources": [
    "src/look.md",
    "src/film.sh"
  ]
}
```

- `src/look.md`: the look brief.
- `src/film.sh`: makes a 512 by 288 test clip with FFmpeg, then one filter graph: highlights above 0.8 isolated, blurred, tinted red-orange and screened back at 0.25, then vignette, then seeded grain last.

**Pull.** `sandbox.run` with the recipe's parameters writes `out/film.mp4`, `out/plain.mp4`.
**Judge first.** `media.verify` on `out/film.mp4`; `measure.visual` of `out/film.mp4` against `out/plain.mp4` (similar, not equal); look at one frame for a neutral white point.
**Worked source.** `examples/common/grid/analog-film-and-archive/` holds a written, unrun version of these files; copy them into the world at the paths above.

## Motion

24 fps (18 for Super 8, 16 for older archive, shown with duplicated frames). Grain and dust change every frame; weave is slow and continuous; flicker is frame-to-frame. Camera moves suit the era: locked or dolly for studio film, handheld for home movies. Cuts on archive can carry a one-frame flash or splice jump.

## Production

This style follows the `live-action-film` production pipeline (lead skill `render-box-cinematic-short`). The stages below change in this style; the rest run as that pipeline says: `conform`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `prep` | Frame at the period aspect and frame rate; Super 8 ran about 12 to 18 frames a second. | `media.verify` | `media.verify`: `media.verify` aspect and frame rate |
| `workflow` | Name the stock, gauge, era and damage level. | `sandbox.run` | `measure.grade`: Grain energy highest in mid-tones; grain frame-to-frame correlation under 0.1; halation absent below luma ... |
| `shoot` | Balance colour first, as colour timing, before other treatment. | `blender.render` | `measure.grade`: Grain energy highest in mid-tones; grain frame-to-frame correlation under 0.1; halation absent below luma ... |
| `dailies` | First and last frames from the First render world on `sandbox.run`, judged before the whole piece is made. | `sandbox.run` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `edit` | Cuts on archive can carry a one-frame flash or splice jump. | as the base stage | `measure.cuts`: hard cuts land on the planned cut times |
| `mix` | Tempo and rhythm: Any tempo of the period; lo-fi sits at 70 to 90 bpm with lazy swing. | `ffmpeg.run`, `sandbox.run`, `sound.patch`, `sound.design` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `grade-deliver` | Render grain as fluctuating silver density, not a fixed overlay. | `video.grade`, `image.film_look`, `audio.fx`, `measure.grain` | `measure.grain`: `measure.grain` varies frame to frame at the declared level |

## Loop

**Look brief.** Analog film and archive adds these lines to `src/look.md`, each with a value: format, stock, strengths, damage, colour, camera, seeds. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes analog film and archive look right"}`; `docs_list {q: "what goes wrong with analog film and archive"}`; `docs_list {q: "how do I check analog film and archive is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): Grain energy by tone: measure frame-to-frame noise standard deviation in shadows, mid-tones and highlights of a flat region; mid-tones highest; Grain is temporal: consecutive frames' noise fields correlate below 0.1; Halation only at highlights: difference from the un-haloed frame is under 0.01 where luma is below 0.5. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: grain energy by tone: measure frame-to-frame noise standard deviation in shadows, mid-tones and highlights of a flat region; mid-tones highest · 2 the full palette, line and light on that still, check: grain is temporal: consecutive frames' noise fields correlate below 0.1 · 3 motion at the look's own cadence (lookup), check: halation only at highlights: difference from the un-haloed frame is under 0.01 where luma is below 0.5 · 4 texture, grade and finish (lookup), check: weave amplitude within the declared range (track a fixed feature or read the applied offsets); every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set the words over the grain, gate weave and scratches, or keep grain under 2 % inside their box.
- Grain energy by tone: measure frame-to-frame noise standard deviation in shadows, mid-tones and highlights of a flat region; mid-tones highest.
- Grain is temporal: consecutive frames' noise fields correlate below 0.1.
- Halation only at highlights: difference from the un-haloed frame is under 0.01 where luma is below 0.5.
- Weave amplitude within the declared range (track a fixed feature or read the applied offsets).
- Clip check: 99.9th percentile below 0.97; 0.1th percentile above 0.015 for print looks.
- Common failures: (1) grain added before the LUT or as a static overlay: move it last and reseed per frame; (2) halation too strong reads as a glow filter: keep the tight ring subtle and the wide scatter at one third; (3) everything turned up at once looks like a costume: give each stage one strength number and keep most under 0.4.
- `measure.text_match` does not read text: it scores how well a picture matches a described subject, and it fails frames that are mostly words unless `allow_text` is set. To check a title, use `measure.layout` on the page's SVG or trace (`expect` lists the strings; contrast and size are checked), or read pixels with tesseract in `sandbox.run`.
- `measure.visual` compares a candidate with a reference (SSIM, PSNR, Delta E, changed pixels). It has no palette or area-share reading: count palette adherence and shares with numpy in `sandbox.run`.

## Not available yet

- Spectral Film LUT (MIT): bake named negative-and-print LUTs from datasheet simulation; the stock shelf for the library.
- spektrafilm: the most praised simulation; its baked LUTs are share-alike (not adopted).
- filmgrainer and glsl-film-grain: grain models with tone weighting.
- utility-dctls (MIT): portable maths for halation, tone curves and grain. The halation, grain and bloom scripts with AGPL, GPL or no licence were rejected; restate their published methods in our own code.
- ComfyUI-Darkroom and Retrolab: permissive sources of stage order and seeded effects.
- EmulsionPresets, t3mujinpack: stills-world presets; check terms before use.
- For the 16mm documentary sub-look: To add: Stock LUT shelf (Spectral Film LUT).
- For the 35mm cinema emulation sub-look: To add: Stock LUT shelf (Spectral Film LUT), ComfyUI-Darkroom.
- For the Faded colour print sub-look: To add: Stock LUT shelf (Spectral Film LUT).
- For the Film damage and leader sub-look: To add: glsl-film-grain.
- For the Halation and bloom only sub-look: To add: utility-dctls.
- For the Silent-era and newsreel sub-look: To add: filmgrainer.
- For the Super 8 home movie sub-look: To add: Stock LUT shelf (Spectral Film LUT), filmgrainer.
- For the grade: Spectral Film LUT; film finish step; filmgrainer; measure grade.

Not verified for this page:

- FFmpeg filter values are starting points assembled from the grading tutorial's stage order and general practice; none was rendered here.
- FFmpeg filter chains run in a `sandbox.run` bash entry (ffmpeg from PATH). `ffmpeg.run` has an allowlist that `render_ops` does not publish and its build has no GPL filter, so avoid `eq`, `boxblur`, `hqdn3d`, `smartblur` and `perspective` everywhere: use `exposure`, `hue=s=`, `curves`, `gblur` instead.
- Grain sizes per format are rules of thumb.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: values come from tutorials for other tools; nothing was rendered.
- Sound: tutorial transcript (band limits from a reference, noise, saturation). Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From qiyascc/ai-skills/skills/film-lab/SKILL.md (MIT).**
- What it teaches: film as three choices (negative stock, print stock, format), applied with the same maths on every shot.
- 1. Pipeline order: decode to scene-linear (a display-referred input gets highlights rebuilt to about 4 stops over grey); exposure into the negative, in stops, and push; halation (red-weighted scatter of highlights) and bloom; negative response; print response; grain; optional gate weave for video.
- 2. Choose by intent: modern cinema daylight, a 250D-like negative with a 2383-like print (classic) or 2393-like (cleaner, richer); night with practical lights, a 500T-like negative, or an 800T-like one for red halos; muted and desaturated, an Eterna-like negative with a 3513-like print; warm skin, a Portra-like negative with a paper print or scan; black and white, a classic or a gritty negative with a 2383-like print for deep blacks.
- 3. Halation and grain size scale with format: 8 mm and 16 mm glow far more, relative to the frame, than 35 mm or 65 mm. Keep chroma grain moderate, because heavy chroma grain reads as video noise.
- 4. Print timing as printer lights: red, green, blue offsets in steps of about 1/40 log each; plus red is warmer.
- 5. Show a contact sheet of 3 to 5 negatives by 2 or 3 prints on one frame and choose there. Deliver the result and a colour-only `.cube` (texture is never in the LUT). For video, colour runs through a 65-point table from the same model; halation and grain are added per frame. Grain is seeded, so the same input gives the same output.
- 6. Say plainly that parametric stocks approximate published behaviour and are not measured profiles; a phone JPEG or Rec.709 input is less accurate than log or raw.
- Where it sits: define the look (contact sheet), write source (stock, print, format, exposure as parameters), render, judge.
- Mapping: `sandbox.run` for the model and the 65-point LUT; texture steps per frame after the LUT; `spektrafilm` (already in the toolkit sheet) is the spectral route when accuracy matters more than speed.
- Does not transfer: the stock names as claims; write "2383-like", never the trade name as a promise.

**From vargHQ/skills/footage-effects/SKILL.md (MIT).**
- What it teaches: texture and damage as short accents with fixed gates.
- 1. Every random value is a hash of the frame number, so a render repeats exactly and any frame can be rendered alone.
- 2. Cap every generated input with the clip duration and `shortest=1`; generated sources never end.
- 3. No bloom, glitch or colour fringe over captions, logos or a centred face; text sits on an untreated layer above the effect.
- 4. Strong settings live in short hits on beats and cuts; presets are given in pixels at 1080p and scale with resolution.
- Where it sits: add complexity, after the grade is approved.
- Mapping: `sandbox.run` (`noise`, `blend`, `geq` and `curves` are not on the `ffmpeg.run` allowlist, so none of these chains runs there); captions composited after the effect.
- Does not transfer: HyperFrames and Remotion variants.

**From palmier-io/palmier-skills color-grading (Apache-2.0), film looks without a LUT.**
- See `render-studio-grade-deliver.md`: toe and shoulder first, then channel crosstalk, split tone, saturation by hue, hue rotation of 8 degrees or less. An Eterna-like look keeps its lifted toe: do not flatten it to "fix" the blacks.

**From https://www.youtube.com/watch?v=7QhA6MWgefM (cited; nothing copied).**
- **What it teaches**: Halation in one pass. George.Colorist, 111k views.
  - Halation is a warm glow around the brightest parts. Build: keep only the highlights, blur them heavily, tint warm orange, screen the result over the picture.
  - Three controls: threshold (where the effect starts; highlights only), intensity, spread (the blur radius; smaller hugs the light source).
  - Less is more. If it tints skin or clothes, raise the threshold and lower the tint. If the white point goes warm, pull the highlights back to neutral afterwards.
  - Match against stills of films with similar light.
- **Operations**: `glsl.render` over the clip: highlight mask by a smooth step on luminance, blur, tint, screen (1 minus the product of the inverses).
- **Agent loop**: define the look (three numbers), judge (the white point stays neutral; the glow appears only around highlights).
- **Does not transfer**: the grading program's node names.

## Sources

- https://www.youtube.com/watch?v=Ln0Ub-HgNgA (texture order, halation)
- https://www.reddit.com/r/colorists/comments/1t3maab/spektrafilm_best_film_simulations/
- https://www.reddit.com/r/ColorGrading/comments/1x89295/film_emulation_in_davinci_resolve_as_separate_ofx/
- https://github.com/JanLohse/spectral_film_lut , https://github.com/andreavolpato/spektrafilm , https://github.com/thatcherfreeman/utility-dctls
- 16mm documentary: https://www.youtube.com/watch?v=45z60vnPOBw
- 16mm documentary: https://www.youtube.com/watch?v=Rozg_MKg7gg
- 35mm cinema emulation: https://www.youtube.com/watch?v=45z60vnPOBw
- 35mm cinema emulation: https://www.youtube.com/watch?v=Rozg_MKg7gg
- Faded colour print: https://www.youtube.com/watch?v=Rozg_MKg7gg
- Faded colour print: https://www.youtube.com/watch?v=45z60vnPOBw
- Film damage and leader: https://www.youtube.com/watch?v=pIr64mLJtdU
- Film damage and leader: https://www.youtube.com/watch?v=zs9IsYjCrAw
- Halation and bloom only: https://www.youtube.com/watch?v=wi5yEiRY5YM
- Halation and bloom only: https://www.youtube.com/watch?v=PjoEmbQRp9E
- Silent-era and newsreel: https://www.youtube.com/watch?v=zs9IsYjCrAw
- Silent-era and newsreel: https://www.youtube.com/watch?v=sjgcwaLFeZ4
- Super 8 home movie: https://www.youtube.com/watch?v=1UKxKFmv1sY
- Super 8 home movie: https://www.youtube.com/watch?v=jrmmJK9QwPo
- Grade: https://www.youtube.com/watch?v=Ln0Ub-HgNgA
- Grade: https://www.youtube.com/watch?v=yRtsx51PW9M
- Sound: https://www.youtube.com/watch?v=nOI0RHcl-2I
- **Practice restated from** https://github.com/qiyascc/ai-skills (MIT) , https://github.com/vargHQ/skills (MIT) , https://github.com/palmier-io/palmier-skills (licence as declared)
- **Practice restated from** https://www.youtube.com/watch?v=7QhA6MWgefM (cited; nothing copied)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/film.sh`) once · search: "Analog film and archive", "film look", "world.render.json"
2. **Fix the look** (write format, stock, strengths, damage, colour, camera, seeds to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run`, `media.probe` · world `world_change` · check: Grain energy by tone: measure frame-to-frame noise standard deviation in shadows, mid-tones and highlights of a flat region; mid-tones highest · search: "film grain", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "16mm documentary", "Super 8 home movie"
4. **Lay out the assembly** (split `src/film.sh` into three fenced blocks, one per part, a blank line above and below each fence, each a pass-through) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "merged by lines"
5. **Build grain** on its own branch (its block of `src/film.sh`: the grain and gate-weave block; rendered alone with the trunk's op and params) · ops `sandbox.run`, `video.frames` · world `world_branch`, `world_change` · check: Grain is temporal: consecutive frames' noise fields correlate below 0.1 · search: "analog film grain"
6. **Build colour** on its own branch (its block of `src/film.sh`: the fade and print colour block; rendered alone with the trunk's op and params) · ops `sandbox.run`, `video.frames` · world `world_branch`, `world_change` · check: Grain is temporal: consecutive frames' noise fields correlate below 0.1 · search: "analog film colour"
7. **Build damage** on its own branch (its block of `src/film.sh`: the dust, scratch and flicker block; rendered alone with the trunk's op and params) · ops `sandbox.run`, `video.frames` · world `world_branch`, `world_change` · check: Grain is temporal: consecutive frames' noise fields correlate below 0.1 · search: "analog film damage"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `video.grade_match` · world `world_change` · check: every item under Checks, legible text included · search: "Analog film and archive grade", "Analog film and archive sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`grain` builds its block of `src/film.sh`; `colour` builds its block of `src/film.sh`; `damage` builds its block of `src/film.sh` · merge order: colour first, then grain, then damage, the order the passes run; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: each block sits between its own comment fences with a blank line on each side, so line merges never touch; a clash in one block is `take_ours` or `take_theirs` by the side-by-side with `out/plain.mp4`. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the 16mm documentary sub-look's values into `src/look.md`, take-b the Super 8 home movie values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
Named stocks: `color.film_lut` bakes a negative, or a negative and its print, from the stocks' datasheets (spectral_film_lut, MIT) into a .cube for `video.grade`; add grain and halation after it with `image.film_look`. Source: https://github.com/JanLohse/spectral_film_lut
