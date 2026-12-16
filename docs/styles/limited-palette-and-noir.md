---
name: limited-palette-and-noir
title: Limited palette and noir
description: The picture is built from a small fixed set of colours, or from black, white and one accent, so shapes separate by value; noir is the dramatic case.
aliases: film noir, noir look, black and white, duotone, two colour, monochrome, selective colour, silhouette, high contrast black and white, restricted palette, sin city style, screen print look, 黑色电影, 双色调, 限色
not: A dot or threshold pattern as the look belongs to Dither, halftone, ASCII and 1-bit; grain, halation and stock colour belong to Analog film and archive.
---

# Limited palette and noir

The picture is built from a fixed, small set of colours, or from black, white and one accent, so shapes separate by value instead of hue. Noir is the dramatic case: one hard light, deep blacks and silhouettes.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Duotone.** Luma mapped through a two-colour ramp from a dark ink to a light ink; no third hue; contrast raised first so the ramp uses its whole range. Also called two-tone, gradient map. Differs by: Two declared hex colours; luma mapped linearly between them after a contrast lift; No pure black or white unless they are the inks; Same LUT on every shot; Optional paper grain at 5 %. Route: Today: any render > `sandbox.run` (palette LUT) > `media.transcode`. Tell it apart by: Every pixel lies within Delta E 4 of the line between the two inks; Both ends of the ramp used: darkest and lightest 5 % near the inks; LUT file delivered.
- **Film noir.** Black and white with one hard key from the side or above, no fill, black area 40 to 70 %, shadows of blinds or smoke for shape, fine grain. Also called noir lighting, low-key black and white. Differs by: One key at 60 to 80 degrees to the side, sun `angle` or spot size small for hard edges; no fill; Black area 40 to 70 % of frame; Desaturate with `hue=s=0`, then `curves` for a steep mid slope; Grain 4 to 6; optional haze volume for light shafts. Route: Today: `blender.render` (hard key) > `sandbox.run` (hue=s=0, curves, noise); Cycles (today): volume haze and hard shadows are exact. EEVEE (GPU machines, being built): `use_shadow_jitter` off and a small light radius keep shadows hard. Tell it apart by: Mean chroma under 0.02; Black area 40 to 70 %; Shadow edge width under 6 px at 1080p.
- **Handheld four-shade palette.** Exactly four fixed shades, shading by pattern dither, 160×144 canvas scaled by whole numbers. Also called Game Boy palette, 4-colour. Differs by: Exactly four shades in a fixed index order; Canvas 160x144, scaled by whole numbers; Shading by 2x2 or 4x4 pattern dither; Sprites limited to three shades plus transparency. Route: Today: `sandbox.run` (indexed palette) > `image.pixel_clean`. Tell it apart by: Unique colours exactly 4; Output size an exact multiple of 160x144; No anti-aliased edge pixels.
- **Screen print and risograph.** Two to four flat inks with halftone tints, misregistration of 1 to 3 px between inks, paper grain, overprint where inks cross. Also called riso look, spot colour poster. Differs by: Two to four inks, each a separate layer multiplied over paper; Misregistration 1 to 3 px per ink, fixed per piece; Tints by halftone dots (30 to 50 rows across the frame height), never by opacity; Paper grain 5 to 10 %; ink mottling 3 %. Route: Today: `svg.render` or any render > `sandbox.run` (separations, offset, multiply). Tell it apart by: Overprint colours appear only where two inks overlap; No continuous tone: tints resolve into dots at full size; Ink count equals the declared count.
- **Selective colour.** Everything desaturated except one hue range kept within about 20 degrees, covering under 10 % of the frame. Also called colour splash, one colour pop. Differs by: Kept hue range about 20 degrees wide; everything else at saturation 0; Kept colour covers under 10 % of the frame; Soft key edge of 2 to 4 px to avoid fringes; Kept object chosen by mask where hue alone is ambiguous. Route: Today: any render > `sandbox.run` (colorhold or mask and composite). Tell it apart by: Pixels outside the mask have chroma under 0.03; Kept colour share 1 to 10 %; No coloured fringe wider than 2 px outside the object.
- **Silhouette and backlight.** Figures as pure black shapes against one bright graded ground, no interior detail, rim light optional at under 5 % of area. Also called silhouette animation, shadow play. Differs by: Figures at luma under 0.03 with no interior detail; Ground a two-colour gradient or one flat colour at luma above 0.5; Optional rim light under 5 % of figure area; Poses designed to read in profile. Route: Today: `blender.render` (emission ground, black holdout) or `svg.render` > `web.capture`; Cycles (today): emission ground with figures as holdout or pure black diffuse. EEVEE (GPU machines, being built): the same, with rim by Shader to RGB. Tell it apart by: Figure interior variance near zero; Figure-to-ground luma difference at least 0.5; Silhouette identified at 160 px.

## What makes it read

1. Colour count is real: after quantising, at least 95 % of pixels sit within Delta E 5 of a palette colour, and the palette has two to six entries.
2. Shapes separate in grey: converted to luma, neighbouring shapes differ by at least 0.15.
3. The accent is rationed: 3 to 10 % of the frame, placed on the subject, never in the background.
4. Area shares follow the plan (60-30-10 within 10 points each).
5. Noir: black is black. At least 30 % of the frame is below luma 0.05 and that is intended; highlights are small and reach 0.9.
6. Noir: one key from the side or behind (60 to 135 degrees off the camera axis), fill ratio 8:1 or more.
7. Gradients are few: flat fields or deliberate two-stop ramps, no rainbow shading.
8. The same palette holds across every shot.

## Define the look first

- Palette: default three colours and paper (for example #0E0E12, #E8E2D0, #C8322A); write hex values and each one's role (dominant, secondary, accent) in `look/palette.json`.
- Value plan: default three values (dark, middle, light) assigned to background, subject, accent.
- Light: default one hard key at 100 degrees from camera, 30 degrees above, no fill; a rim from behind at half the key.
- Line: default none; shapes meet as flat fields.
- Camera: default strong diagonals and low or high angles for noir; flat frontal for graphic palettes.
- Motion: default slow, with shadows doing the moving (blinds, passing lights).
- Texture: default clean for graphic palettes; grain at 4 to 6 % and haze for noir. Grain is read as `measure.grade` `texture.grain` (twice the noise's standard deviation, per cent): 4 to 6 for noir, under 1 for a graphic palette.

## Build it

### Cycles route

1. View transform Standard for flat palettes (colours stay as chosen); AgX with look "High Contrast" for noir.
2. Noir light: one Spot light (blend 0.05 for a hard edge, radius 0.01 m), strength set so the lit side of a face reads 0.6 to 0.7; world black; no fill. Add a volume cube with Principled Volume density 0.01 to 0.03 for visible shafts. Put a gobo (a plane with slats) in front of the key for blind shadows.
3. Rim: a second spot from behind at half strength, aimed at the silhouette edge.
4. Black and white: compositor RGB to BW, then RGB Curves with the black point at 0.04 and a steep middle.
5. Palette from a colour render: compositor Color Ramp set to Constant interpolation driven by luma (one stop per palette colour) gives a hard gradient map; set to Linear for a duotone.
6. Accent: render the accent object with an Object Index mask (`passes: true` gives `object_id`), keep its colour and gradient-map everything else.
7. Render at 64 to 128 samples; haze needs 256 or denoise.

### In a page or shader

- Design with palette variables only (`--c0` to `--c3`); no other colour literal in the page. Captured by `web.capture`.
- Gradient map in a fragment shader (`glsl.render`): `luma = dot(rgb, vec3(0.2126, 0.7152, 0.0722))`, then pick the palette entry by thresholds (for three colours: 0.33 and 0.66), or `mix` between two colours for a duotone.
- Ordered dithering between two neighbouring palette entries when a ramp is needed (see the Dither, halftone, ASCII and 1-bit style).

### On footage

- Palette: `palettegen=max_colors=4` on a reference, then `paletteuse=dither=none` (or `bayer:bayer_scale=3`) on the clip; or bake a palette LUT and apply it with `lut3d` inside `sandbox.run` (the `lut3d` filter is not on the `ffmpeg.run` allowlist).
- Black and white: `hue=s=0`, then `curves` with points 0/0, 0.25/0.12, 0.75/0.88, 1/1, then grain `noise=alls=6:allf=t`.
- Keep one accent: `colorhold=color=0xC8322A:similarity=0.25:blend=0.1` (or key the accent with `image.segment` and composite).

### Grade and finish

- **View transform:** Standard for flat palettes; AgX with a high-contrast look for noir, then black and white.
- **Contrast:** Noir: 30 to 70 % of pixels under 0.05, small highlights to 0.9, key-to-fill 8:1 or more. Palettes: adjacent shapes differ by at least 0.15 luma.
- **Palette and saturation:** Two to four colours, or black, white and one accent at 3 to 10 % of the frame. Build with a gradient map (luma thresholds to palette entries) or a palette LUT.
- **Texture and order:** Noir: haze in the scene, grain 0.3 to 0.4 last, soft vignette. Graphic palettes: none; quantise last, after any blur.
- **Measure:** Palette adherence at least 95 % within Delta E 5; area share per colour; black share; accent share.
- **Apply with:** `blender.render` (spot key, volume, RGB to BW, constant Color Ramp), `sandbox.run` (`lut3d`, `hue=s=0`, `curves`), `glsl.render`.

### Sound

- **Palette:** Few instruments, as few as the colours: muted trumpet or saxophone, upright bass, brushed drums, a lone piano; or a single cello. Rain, a far siren, footsteps on wet stone, a match strike, a room clock. Silence is used on purpose.
- **Tempo and rhythm:** 60 to 90 bpm, swung, or free time. One sound at a time; let it ring.
- **Mix and effects:** Dark and close: low-pass the whole mix gently above 9 kHz, a medium room on the horn, footsteps dry and near. Wide dynamic range with real quiet; film profile -27 LUFS, or -16 for web.
- **Made with:** `music.midi` + `music.render` (upright bass and brushed drums need the CC0 jazz kit, to add), `sound.cues` ambience (rain), `foley.events`, `mix.build` profile film. Library: ambience.

### Operations and skills used today

`blender.render`, `blender.preview`, `ffmpeg.run`, `sandbox.run`, `glsl.render`, `web.capture`, `svg.render`, `image.edit` (grade op), `image.pixel_clean` (palette snap for pixel art), `image.segment`.

### Worked source

A first-test source for this style is in `examples/common/grid/limited-palette-and-noir/` (written from reading, not run).

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "A test clip reduced to four colours with crushed shadows, beside the plain clip.",
  "style": "Limited palette and noir",
  "checks": [
    "at most four colours in any frame",
    "the darkest third of the frame is one colour",
    "the subject still separates from the ground"
  ],
  "op": "sandbox.run",
  "params": {
    "runtime": "bash",
    "entry": "src/palette.sh",
    "outputs": "declared",
    "paths": [
      "out/noir.mp4",
      "out/plain.mp4"
    ]
  },
  "sources": [
    "src/look.md",
    "src/palette.sh"
  ]
}
```

- `src/look.md`: the look brief.
- `src/palette.sh`: makes a 512 by 288 test clip with FFmpeg, raises contrast, and maps it to a four-colour palette with `palettegen` and `paletteuse` at a fixed palette size.

**Pull.** `sandbox.run` with the recipe's parameters writes `out/noir.mp4`, `out/plain.mp4`.
**Judge first.** count unique colours on three `video.frames` stills in `sandbox.run`; `media.verify` on the output.
**Worked source.** `examples/common/grid/limited-palette-and-noir/` holds a written, unrun version of these files; copy them into the world at the paths above.

## Motion

Any frame rate; 24 fps for noir. Movement is slow and the light moves more than the camera: sweeping headlights, a swinging lamp, blinds. Cuts are hard. In graphic palettes, animate by swapping which palette role a shape has (a colour "wipe") instead of fading through colours that are not in the palette.

## Production

This style follows the `live-action-film` production pipeline (lead skill `render-box-cinematic-short`). The stages below change in this style; the rest run as that pipeline says: `conform`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `prep` | Camera: default strong diagonals and low or high angles for noir; flat frontal for graphic palettes. | as the base stage | `media.verify`: the camera or layout test decodes at the declared width, height and fps |
| `workflow` | Decide the palette: black, white, two greys and at most one accent. | `video.segment`, `measure.grade`, `measure.layout`, `sandbox.run` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `shoot` | Treat the shadow as the subject: control the light source so dark areas are designed. | `blender.render`, `sandbox.run`, `ffmpeg.run` | `measure.grade`: Palette adherence at least 95 % within Delta E 5; area share per colour; black share; accent share. |
| `dailies` | First and last frames from the First render world on `sandbox.run`, judged before the whole piece is made. | `sandbox.run` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `edit` | Cuts are hard. | as the base stage | `measure.cuts`: hard cuts land on the planned cut times |
| `mix` | Tempo and rhythm: 60 to 90 bpm, swung, or free time. One sound at a time; let it ring. | `music.midi`, `music.render`, `sound.cues`, `foley.events` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `grade-deliver` | Convert to black and white with per-channel mixing and add grain. | `measure.grade`, `measure.visual`, `blender.render`, `sandbox.run` | `measure.grade`: `measure.grade` shows black point near zero and contrast above the brief's floor |

## Loop

**Look brief.** Limited palette and noir adds these lines to `src/look.md`, each with a value: palette, value plan, light, line, camera, motion, texture. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes limited palette and noir look right"}`; `docs_list {q: "what goes wrong with limited palette and noir"}`; `docs_list {q: "how do I check limited palette and noir is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): Palette adherence: quantise a frame to the declared palette and measure the share of pixels within Delta E 5 (script with `colour` in `sandbox.run`); pass at 95 %; Area shares per palette colour against the plan; Grey test: luma difference between each pair of adjacent regions at least 0.15. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: palette adherence: quantise a frame to the declared palette and measure the share of pixels within Delta E 5 (script with `colour` in `sandbox.run`); pass at 95 % · 2 the full palette, line and light on that still, check: area shares per palette colour against the plan · 3 motion at the look's own cadence (lookup), check: grey test: luma difference between each pair of adjacent regions at least 0.15 · 4 texture, grade and finish (lookup), check: noir: share of pixels under 0.05 between 30 and 70 %; 98th percentile above 0.85; every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: the accent colour on a solid area of one ground, never across both halves of a split or over stripes.
- Palette adherence: quantise a frame to the declared palette and measure the share of pixels within Delta E 5 (script with `colour` in `sandbox.run`); pass at 95 %.
- Area shares per palette colour against the plan.
- Grey test: luma difference between each pair of adjacent regions at least 0.15.
- Noir: share of pixels under 0.05 between 30 and 70 %; 98th percentile above 0.85.
- Common failures: (1) fades and anti-aliasing create dozens of in-between colours: quantise last, or accept an anti-aliasing tolerance of 5 % of pixels; (2) the noir frame is merely dark and flat: raise the key, remove fill, add a rim so the silhouette reads; (3) the accent is spent on the background: mask it to the subject.
- `measure.text_match` does not read text: it scores how well a picture matches a described subject, and it fails frames that are mostly words unless `allow_text` is set. To check a title, use `measure.layout` on the page's SVG or trace (`expect` lists the strings; contrast and size are checked), or read pixels with tesseract in `sandbox.run`.
- `measure.visual` compares a candidate with a reference (SSIM, PSNR, Delta E, changed pixels). It has no palette or area-share reading: count palette adherence and shares with numpy in `sandbox.run`.

## Not available yet

- lutgen-rs: a LUT that maps any image onto a named palette; one LUT serves every shot.
- LUT shelf in the asset library (gap): named palette and duotone LUTs to pick instead of inventing.
- coloraide: palette building and Delta E in perceptual spaces.
- pillow-lut-tools: build and apply LUTs in a script.
- colour (colour-science): Delta E and adherence checks.
- FFmpeg scopes as data: waveform numbers for the black share.
- For the Duotone sub-look: To add: lutgen-rs, pillow-lut-tools.
- For the Film noir sub-look: To add: Stock LUT shelf (Spectral Film LUT).
- For the Handheld four-shade palette sub-look: To add: hitherdither.
- For the Screen print and risograph sub-look: To add: didder, lutgen-rs.
- For the Selective colour sub-look: To add: none.
- For the Silhouette and backlight sub-look: To add: none.
- For the grade: lutgen-rs; LUT shelf; colour-science; measure grade.

Not verified for this page:

- Light values for noir are starting points from general practice, not from a tutorial read for this page; nothing was rendered.
- FFmpeg filter chains run in a `sandbox.run` bash entry (ffmpeg from PATH). `ffmpeg.run` has an allowlist that `render_ops` does not publish and its build has no GPL filter, so avoid `eq`, `boxblur`, `hqdn3d`, `smartblur` and `perspective` everywhere: use `exposure`, `hue=s=`, `curves`, `gblur` instead.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: Noir light values are general practice. Nothing was rendered.
- Sound: written from general practice; no tutorial read. Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From luckdvr/photo-riso-poster (MIT).**
- Ink count as the rule of the style: two or three inks, each tied to a colour role measured from the source; paper temperature follows the source; slight misregistration between ink layers and fine grain are the print signature. See `key-art-poster-and-cover-still.md` for the layout numbers.

**From colorcet (CC BY 4.0, Peter Kovesi's maps) and cmcrameri (MIT, Fabio Crameri's Scientific colour maps).**
- 1. A limited palette can be sampled from a perceptually uniform map at N evenly spaced points: steps then look even in lightness, which a hand-picked ramp rarely achieves. Use a linear map for a duotone or tritone ramp, a diverging map for two opposed inks around a neutral, a cyclic map for hue loops in a seamless loop.
- 2. Attribution line to ship with any output that uses the colorcet maps: "Colour maps by Peter Kovesi (colorcet), CC BY 4.0". Crameri's maps ask for a citation of the Scientific colour maps release.
- 3. Check a palette in grey: if two inks share a lightness, a noir frame loses the shape they separate.
- Where it sits: look up, write source.
- Mapping: `sandbox.run` builds a `.cube` or a gradient-map step from N samples; `glsl.render` takes the samples as a uniform array.

## Sources

- https://www.youtube.com/watch?v=RdAEf6A7WwQ
- https://www.reddit.com/comments/1qkd7tu , https://www.reddit.com/comments/1ro11xa , https://www.reddit.com/comments/1w7uprs , https://www.reddit.com/comments/1q76ddr
- https://github.com/ozwaldorf/lutgen-rs , https://ffmpeg.org/ffmpeg-filters.html#paletteuse
- Duotone: https://ffmpeg.org/ffmpeg-filters.html#lut3d
- Duotone: https://ffmpeg.org/ffmpeg-filters.html#curves
- Film noir: https://www.youtube.com/watch?v=jsmVL7SDp5Y
- Film noir: https://www.youtube.com/watch?v=Vw42FUyh-hA
- Handheld four-shade palette: https://www.youtube.com/watch?v=PNtMAxYaGyg
- Screen print and risograph: https://www.youtube.com/watch?v=NG0PFDELrb0
- Screen print and risograph: https://www.youtube.com/watch?v=KAqw7wy5K5I
- Selective colour: https://www.youtube.com/watch?v=k2y5GC3bHqI
- Selective colour: https://www.youtube.com/watch?v=r76XMnTGZkY
- Silhouette and backlight: https://www.youtube.com/watch?v=vKM0R_sRa2I
- Silhouette and backlight: https://www.youtube.com/watch?v=jsmVL7SDp5Y
- Grade: https://www.youtube.com/watch?v=RdAEf6A7WwQ
- Sound: https://en.wikipedia.org/wiki/Film_noir
- **Practice restated from** https://github.com/luckdvr/photo-riso-poster (MIT)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `sandbox.run` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/palette.sh`) once · search: "Limited palette and noir", "film noir", "world.render.json"
2. **Fix the look** (write palette, value plan, light, line, camera, motion, texture to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `sandbox.run` · world `world_change` · check: Palette adherence: quantise a frame to the declared palette and measure the share of pixels within Delta E 5 (script with `colour` in `sandbox.run`); pass at 95 % · search: "noir look", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `sandbox.run` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Film noir", "Duotone"
4. **Lay out the assembly** (split `src/palette.sh` into three fenced blocks, one per part, a blank line above and below each fence, each a pass-through) · ops `sandbox.run` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "merged by lines"
5. **Build light** on its own branch (its block of `src/palette.sh`: the contrast and shadow block; rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.segment` · world `world_branch`, `world_change` · check: Area shares per palette colour against the plan · search: "limited palette light"
6. **Build palette** on its own branch (its block of `src/palette.sh`: the palette map block; rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.segment` · world `world_branch`, `world_change` · check: Area shares per palette colour against the plan · search: "limited palette palette"
7. **Build grain** on its own branch (its block of `src/palette.sh`: the grain and vignette block; rendered alone with the trunk's op and params) · ops `sandbox.run`, `image.segment` · world `world_branch`, `world_change` · check: Area shares per palette colour against the plan · search: "limited palette grain"
8. **Assemble** (Assemble by merge below) · ops `sandbox.run` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `ffmpeg.run` · world `world_change` · check: every item under Checks, legible text included · search: "Limited palette and noir grade", "Limited palette and noir sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`light` builds its block of `src/palette.sh`; `palette` builds its block of `src/palette.sh`; `grain` builds its block of `src/palette.sh` · merge order: light, then palette, then grain; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: each block sits between comment fences with a blank line around it; a clash is `take_ours` or `take_theirs` by the side-by-side with `out/plain.mp4`. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Film noir sub-look's values into `src/look.md`, take-b the Duotone values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
