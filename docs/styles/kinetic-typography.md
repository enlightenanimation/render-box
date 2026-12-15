---
name: kinetic-typography
title: Kinetic typography
description: The words are the picture: their size, weight, position and timing carry the meaning, for muted viewing, lyric videos, quotes, titles and ads.
aliases: kinetic type, moving text, animated text, text animation, typography animation, lyric typography, word by word captions, big captions, title sequence type, variable font animation, quote video, 动态文字, 文字动画, 动态排版
not: Shapes and icons with supporting type belong to Motion graphics.
---

# Kinetic typography

The words are the picture, and their size, weight, position and timing carry the meaning. It is made for muted viewing, lyric videos, quotes, titles and ads.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Big captions.** One to three words at a time, 8 to 10% of frame height, active word coloured, pop of 110% over 3 frames. Also called bouncing captions, word by word subtitles, hormozi captions. Differs by: One to three words; 8 to 10% of frame height; lower-middle third; Active word in the accent colour; others white with a 6 to 8 px dark stroke; Pop from 110% over 3 frames; Never across a cut; Burned in with `ffmpeg.run` overlay from an alpha page capture or PNG frames. Route: `audio.transcribe` > `web.capture` > `ffmpeg.run` overlay. Tell it apart by: Onsets within 2 frames; Caption box inside the platform's safe area (bottom 20% clear); Against Speech typography: sits over footage, fixed place.
- **Lyric typography edit.** Words hit on syllables with shake, blur and scale pops of 2 to 4 frames; fonts change per phrase. Also called lyric video, typography edit, amv typography. Differs by: Word times from `audio.transcribe`, corrected by hand against the lyric sheet; Pops of 2 to 4 frames from 130% to 100%; shake of 4 to 8 px for 3 frames on accents; Font changes per phrase (2 or 3 families); Background: dark, blurred stills or flat colour; Text 10 to 18% of frame height. Route: `audio.transcribe` > `web.capture` > `mix.build`. Tell it apart by: Word onsets within 2 frames of sung times; tesseract in `sandbox.run` reads sampled frames against the lyric; Against Big captions: layout and font change with the phrase.
- **Speech typography.** Phrases of at most 7 words follow a voice; key word 1.5 to 2 times larger; calm moves of 0.3 s. Also called kinetic type for speeches, quote animation. Differs by: At most 7 words on screen; key word 1.5 to 2 times larger; Each word appears 1 to 2 frames before it is spoken; Moves of 0.3 s; no shake; Two colours and one typeface in two weights; Scene change every sentence. Route: `audio.transcribe` > `web.capture`. Tell it apart by: Onsets within 2 frames of word times; `measure.layout`: no overlap, margins 6% or more; Against Lyric edit: calm motion, one typeface.
- **Text reveal and mask.** Lines rise from behind a mask (overflow hidden), 0.5 s, stagger 80 ms a line. Also called reveal text, text mask animation. Differs by: Each line in a wrapper with overflow hidden; the line translates from 110% to 0; 0.5 s per line, stagger 80 ms; Ease out strongly (cubic-bezier 0.16, 1, 0.3, 1); Exit upward in 0.3 s; Works at any size; leave 0.15 em of padding for descenders. Route: `web.capture`. Tell it apart by: Mid-reveal frame shows a clean horizontal cut through glyphs; Descenders are not clipped at rest; Against Variable-font: glyph shapes never change.
- **Title sequence type.** Slow tracked-out capitals, fades of 1 s, holds of 3 s, one typeface, type small in a wide frame. Also called film title design, opening titles. Differs by: Capitals tracked 150 to 300, 3 to 5% of frame height; Fades of 1 s, holds of 3 s; One typeface; placement off-centre on a grid; Slow drift of 1 to 2% over the hold; Black or footage ground. Route: `web.capture`. Tell it apart by: Each card holds 3 s or more (`measure.cuts`); Text area under 10% of the frame; Against Speech typography: no voice sync, small type.
- **Variable-font animation.** Weight, width or slant axes animate per letter (for example wght 300 to 900) while position stays still. Also called variable type, weight animation, stretchy type. Differs by: A variable font with the axes named in its file (read with fontTools); `font-variation-settings: 'wght' 300` to `900` over 0.6 to 1 s, staggered 30 ms a letter; Width axis changes need fixed line boxes to stop reflow; Hold extremes 0.3 s; One word or line; long text reflows badly. Route: `web.capture` or `sandbox.run` (Coldtype). Tell it apart by: Ink coverage changes between two frames while the text box stays within 2 px; tesseract in `sandbox.run` reads the word at both extremes; Against Text reveal: position is still, shape moves.

## What makes it read

1. Every word is on screen and still for at least 250 to 300 ms.
2. The key word is 25 to 40% of frame height; support text is 3 to 5%. Nothing readable is under 4%.
3. One or two typefaces. Contrast by weight and size, not by many colours.
4. Two colours and one accent. The accent marks one word per phrase.
5. Words appear within one frame of when they are spoken or of the beat.
6. Per-letter stagger is 20 to 50 ms; per-word moves are a single action (slide, scale or mask reveal).
7. Text stays inside the platform safe area: 10% margins on 9:16 top and sides, 20% at the bottom.
8. The ground cuts or inverts on downbeats instead of the text changing colour.

## Define the look first

- Typeface: default one heavy grotesque or one variable font with weight 300 to 900. Search the library with `library_search` kind font before anything else and send the file as a page input.
- Palette: default off-white on near-black with one accent.
- Layout: left-aligned stack, or centred single word.
- Timing source: narration (word times from `audio.transcribe`), or music (beats from `beat_this` in `sandbox.run`).
- Motion: default mask reveal for lines, scale pop for single words.
- Camera: none, or a 3D parent that turns 90 degrees between phrases.
- Texture: none; grain and glow belong to the grade.

## Build it

### Cycles route

Text objects with Extrude 0 and an Emission material for flat type, or Extrude 0.05 with a bevel for dimensional titles. Per-letter animation needs Geometry Nodes: String to Curves, then Instance on Points with a per-index delay. Orthographic camera for flat work. This is the Cycles route and works today; EEVEE route (GPU machines, being built): engine `BLENDER_EEVEE` with the same emission materials, 8 to 16 samples, no lights.

### In a page

1. Get word timing: `audio.transcribe` gives every word with start and end. Write `words.json` and group words into phrases of at most 5 words or 1.5 seconds.
2. Split text into spans per line, word and letter in the page script (no library needed: wrap each word and letter in `inline-block` spans). Load the font with `@font-face` from a relative path and wait for `document.fonts.ready` before the first draw.
3. Mask reveal: put each line in a parent with `overflow: hidden` and translate the child from 110% to 0 on Y over 400 to 500 ms with a steep ease (cubic-bezier 0.2, 0.9, 0.1, 1).
4. Scale pop: scale 0.6 to 1 with opacity over 150 ms, back-out ease, then hold.
5. Variable axes: animate `font-variation-settings: "wght" 300` to `900` over 4 to 6 frames on the beat.
6. Tracking: open `letter-spacing` from -0.02em to 0.08em across a hold.
7. Smear: for 1 or 2 frames in the middle of a fast move, scale the word 115 to 130% along the travel axis.
8. Fit: measure each phrase with `getBoundingClientRect` and scale it to the target width, so no phrase overflows.
9. Type as paths: for outline draw-on, per-point wobble or letters that break apart, load `vendor/opentype.min.js`, read the font file you sent (`opentype.parse` of its bytes from `fetch`), and take `font.getPath(text, x, baseline, size, {kerning: true})`; draw its commands to a canvas or write `toPathData()` into an SVG `<path>`. The outline sits exactly where the font's metrics put it, so a path line and a live text line of the same font, size and baseline overlap; check one frame with `measure.visual` against the live text before animating the points.

### As frames from Python

Draw frames with Pillow (`ImageFont.truetype`, including variable-font axes through `set_variation_by_axes`) and encode with ffmpeg. Use for stacked-poster layouts that are computed, and when exact glyph outlines are needed.

### In a shader

Only for backgrounds and for text made from distance functions. The op takes no textures, so it cannot draw a font atlas today.

### On footage

Render the text with a transparent ground and overlay with `ffmpeg.run`. For captions on a talking clip see the Social short with captions row.

### Grade and finish

- **View transform:** None; display colours.
- **Contrast:** Maximum between text and ground: ratio at least 7:1 for the main words. Two or three values in total.
- **Palette and saturation:** Two colours and one accent. The accent marks the stressed word.
- **Texture and order:** Almost none. Optional film-title looks: slight glow on light text over dark (blur 0.5 % of width, screen at 15 %), gate weave and grain for retro titles. Never blur or grain the text enough to soften edges.
- **Measure:** Contrast ratio; tesseract in `sandbox.run` reads every word (`measure.text_match` scores a picture against a described subject and reads no letters); edge sharpness of glyphs unchanged after finishing.
- **Apply with:** `web.capture`, `typst.compile`, `ffmpeg.run`.

### Sound

- **Palette:** The voice or the song is the lead and the type follows it. Around it: a tick or tap for each word's arrival, a heavier hit for emphasised words, whooshes for line changes, a typewriter or keyboard sound for typed text. Music with a strong, simple pulse: drums and bass, hip-hop or electronic.
- **Tempo and rhythm:** Follow the speech rhythm, not a grid: each sound sits on its word's onset. With music, 85 to 110 bpm leaves room for words.
- **Mix and effects:** Keep word sounds very short (under 80 ms) and 12 dB or more under the voice, or they mask consonants. Emphasis hits get a low layer at 60 to 100 Hz. Duck music 8 to 12 dB under speech. -14 LUFS.
- **Made with:** `audio.transcribe` for word times, `sound.design` (ticks, hits), `mix.build` (the `duck` entry of its mix spec) and the masking check. To add: forced alignment for exact word onsets.

### Operations and skills used today

`web.capture`, `web.snapshot`, `audio.transcribe`, `audio.speak`, `sandbox.run` (Pillow, tesseract, beat_this), `measure.layout`, `measure.text_match`, `video.frames`; hosted GSAP; library fonts; skills `render-box-pages`, `render-box-read-text`, `render-box-speech`.

### Worked source

A first-test source for this style is in `examples/common/grid/kinetic-typography/` (written from reading, not run).

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "Three words arrive one after another on the beat and hold, two seconds.",
  "style": "Kinetic typography",
  "checks": [
    "no text is clipped or overlapping",
    "each word is fully visible for at least 0.5 s",
    "the text read back equals the script"
  ],
  "op": "web.capture",
  "params": {
    "fps": 30
  },
  "sources": [
    "index.html",
    "src/look.md",
    "assets/font.woff2"
  ]
}
```

- `index.html`: three words as separate elements in one font from `assets/`, each rising 40 px with an ease-out 0.3 s apart, driven by the capture's seek time; high contrast on a plain ground.
- `src/look.md`: the look brief.
- `assets/font.woff2`: one variable font from the library with a weight axis.

**Pull.** `web.capture` with the recipe's parameters writes `out/capture.mp4`, its length set by the page's own `data-duration` (2 seconds here).
**Judge first.** `measure.layout` on a `web.snapshot` at 1.9 s; tesseract in `sandbox.run` for the words (`measure.text_match` scores a picture against a described subject and reads no letters).
**Worked source.** `examples/common/grid/kinetic-typography/` holds a written, unrun version of these files; copy them into the world at the paths above.

## Motion

30 fps. On ones. Entrances 100 to 500 ms, no exits longer than 200 ms; most words simply cut off. At most one moving phrase at a time. Camera turns between phrases take 8 to 12 frames.

## Production

This style follows the `motion-graphics` production pipeline (lead skill `render-box-title-and-logo-sting`). The stages below change in this style; the rest run as that pipeline says: `brief`, `copy`, `storyboard`, `animatic`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `style-frames` | Let the titles be part of the picture, as early title sequences did. | `audio.transcribe`, `sandbox.run`, `measure.layout`, `blender.render` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `animation` | Camera: none, or a 3D parent that turns 90 degrees between phrases. | `audio.transcribe`, `video.frames`, `sandbox.run`, `ffmpeg.run` | `media.verify`: the camera or layout test decodes at the declared width, height and fps |
| `sound` | Tempo and rhythm: Follow the speech rhythm, not a grid: each sound sits on its word's onset. With music, 85 to 110 bpm leaves room for words. | `audio.transcribe`, `sound.design`, `mix.build`, `web.capture` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `deliver` | View transform: None; display colours. | `sandbox.run`, `web.capture`, `typst.compile`, `ffmpeg.run` | `measure.layout`: `measure.layout` on an SVG export of each rest frame for margins and overlaps. |

## Loop

**Look brief.** Kinetic typography adds these lines to `src/look.md`, each with a value: typeface, palette, layout, timing source, motion, camera, texture. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes kinetic typography look right"}`; `docs_list {q: "what goes wrong with kinetic typography"}`; `docs_list {q: "how do I check kinetic typography is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): Read the frames back: sample a frame per phrase with `video.frames`, run tesseract in `sandbox.run`, and compare with `words.json`. Every phrase must be read; On-screen time per word at least 250 ms, computed from the timeline; Onset error: each word's first visible frame within 1 frame of its spoken start. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: read the frames back: sample a frame per phrase with `video.frames`, run tesseract in `sandbox.run`, and compare with `words.json`. Every phrase must be read · 2 the full palette, line and light on that still, check: on-screen time per word at least 250 ms, computed from the timeline · 3 motion at the look's own cadence (lookup), check: onset error: each word's first visible frame within 1 frame of its spoken start · 4 texture, grade and finish (lookup), check: `measure.layout` on an SVG export of each rest frame for margins and overlaps; every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- Signature: run `measure.grade` with `style: "kinetic-typography"` on each still; it checks a near-black ground, not letterbox bars (`clipped.black` at most 0.05); no texture (`texture.grain` at most 0.15); one accent (`hues.count` at most 1); light type on near-black (`luma.mean` at most 30). A take that fails it does not read as this style, however its colours look.
- Read the frames back: sample a frame per phrase with `video.frames`, run tesseract in `sandbox.run`, and compare with `words.json`. Every phrase must be read.
- On-screen time per word at least 250 ms, computed from the timeline.
- Onset error: each word's first visible frame within 1 frame of its spoken start.
- `measure.layout` on an SVG export of each rest frame for margins and overlaps.

Common failures:
- Font fallback: the page drew before the font loaded. Wait for `document.fonts.ready` and check a snapshot.
- Unreadable speed: more than four words a second. Group into phrases and hold.
- Text outside the safe area on 9:16: fit to width with margins.

## Not available yet

- Coldtype: Python typography on Skia with variable axes and per-glyph timing.
- Splitting.js: line, word and letter splitting with index variables.
- msdfgen: sharp glyph distance fields for shader glow and dissolve, once shaders take textures.
- drawbot-skia: scripted type layouts to PNG, SVG and MP4.
- kinetic-typography-skills: recipes to fold into the skill.
- For the Big captions sub-look: ctc-forced-aligner.
- For the Lyric typography edit sub-look: ctc-forced-aligner, Splitting.js (and SplitType).
- For the Speech typography sub-look: Splitting.js (and SplitType).
- For the Title sequence type sub-look: opentype.js.
- For the Variable-font animation sub-look: Coldtype, opentype.js.
- For the grade: film finish step for retro titles; coloraide.

Not verified for this page:

- Nothing was rendered for this page. The 250 ms reading floor and the size percentages are from maker practice and published examples, not from a test with viewers. Pillow's variable-font call needs the image's FreeType built with variation support; not checked.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Grade: No tutorial read. Nothing was rendered.
- Sound: written from general practice; no tutorial read. Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From scenario-labs/skills/skills/dcc/after-effects/scenario-after-effects-typography (MIT).**
- **What it teaches**:
  - The grammar of kinetic type is animator plus selector: a property change (position, scale, rotation, opacity, tracking, blur) applied through a range that sweeps across units; the unit is chosen by grouping (character, word, line). "Character rise" and "one at a time" are both the same animator with different selector shapes.
  - In and out moves are offsets from the layer's in point and out point, with ease out on the way in and ease in on the way out; one expression can serve both ends.
  - Tracking animation: fit the starting tracking so the line still fits its box (about 1 px steps), then animate to rest.
  - Per-character 3D: move the character anchor in depth (for example 200 px) and then rotate on Y, so letters swing rather than spin in place.
  - Motion blur at shutter 180, phase -90, as the default film look for fast type.
  - Legibility gates: contrast of each colour run against its ground, and a dwell time long enough to read the phrase; timing comes from phrases of the transcript, never single words.
  - Font checks before layout: the font exists and has glyphs for the text; variable fonts expose axes with tag, min and max.
- **Agent loop**: look up (the grammar), write source (a per-unit stagger with a range function on our page timeline), judge (tesseract in `sandbox.run` for exact text, contrast and dwell).
- **Does not transfer**: After Effects and its scripting names: nothing runs there. In page code the animator and selector become split text units plus a stagger; variable-font axes in capture have not been tried.

## Sources

- https://www.youtube.com/watch?v=Shgr6TkJTDI, https://coldtype.goodhertz.com/ , https://github.com/opentypejs/opentype.js , https://github.com/shshaw/Splitting
- Big captions: https://www.youtube.com/watch?v=CBE1PkDRONc
- Lyric typography edit: https://www.youtube.com/watch?v=Eq0ddl7RFCs
- Lyric typography edit: https://www.youtube.com/watch?v=WGvtliE1298
- Speech typography: https://www.youtube.com/watch?v=Shgr6TkJTDI
- Speech typography: https://www.youtube.com/watch?v=UahA-6QYfC0
- Text reveal and mask: https://www.youtube.com/watch?v=FQcp1tKf2qY
- Text reveal and mask: https://www.youtube.com/watch?v=16kTqBUh8mM
- Title sequence type: https://www.youtube.com/watch?v=16kTqBUh8mM
- Title sequence type: https://www.artofthetitle.com/
- Variable-font animation: https://coldtype.goodhertz.com/
- Variable-font animation: https://www.youtube.com/watch?v=uP5joFUSrrw
- Sound: https://en.wikipedia.org/wiki/Kinetic_typography
- **Practice restated from** https://github.com/scenario-labs/skills (MIT)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 3: animation segments, merged in order).

1. **Create the world** · ops `web.capture` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`index.html`, `src/look.md`, `assets/font.woff2`) once · search: "Kinetic typography", "kinetic type", "world.render.json"
2. **Fix the look** (write typeface, palette, layout, timing source, motion, camera, texture to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `web.capture` · world `world_change` · check: Signature: run `measure.grade` with `style: "kinetic-typography"` on each still; it checks a near-black ground, not letterbox bars (`clipped.black` at most 0.05); no texture (`texture.grain` at most 0.15); one accent (`hues.count` at most 1); light type on near-black (`luma.mean` at most 30) · search: "moving text", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `web.capture` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Big captions", "Text reveal and mask"
4. **Lay out the assembly** (a stub that renders nothing at `src/parts/seg01.js`, `src/parts/seg02.js`, `src/parts/seg03.js`, `src/cut.json` with each segment's frame range and start frame; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `web.capture` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build seg-01** on its own branch (`src/parts/seg01.js`: the first line's motion; rendered alone with the trunk's op and params) · ops `web.capture`, `audio.transcribe` · world `world_branch`, `world_change` · check: Read the frames back: sample a frame per phrase with `video.frames`, run tesseract in `sandbox.run`, and compare with `words.json`. Every phrase must be read · search: "kinetic typography seg 01"
6. **Build seg-02** on its own branch (`src/parts/seg02.js`: the second line's motion; rendered alone with the trunk's op and params) · ops `web.capture`, `audio.transcribe` · world `world_branch`, `world_change` · check: Read the frames back: sample a frame per phrase with `video.frames`, run tesseract in `sandbox.run`, and compare with `words.json`. Every phrase must be read · search: "kinetic typography seg 02"
7. **Build seg-03** on its own branch (`src/parts/seg03.js`: the third line's motion; rendered alone with the trunk's op and params) · ops `web.capture`, `audio.transcribe` · world `world_branch`, `world_change` · check: Read the frames back: sample a frame per phrase with `video.frames`, run tesseract in `sandbox.run`, and compare with `words.json`. Every phrase must be read · search: "kinetic typography seg 03"
8. **Assemble** (Assemble by merge below) · ops `web.capture` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `measure.layout`, `measure.text_match` · world `world_change` · check: every item under Checks, legible text included · search: "Kinetic typography grade", "Kinetic typography sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`seg-01` builds `src/parts/seg01.js`; `seg-02` builds `src/parts/seg02.js`; `seg-03` builds `src/parts/seg03.js` · merge order: segments in timeline order, 01, 02, 03; check each cut; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: timings are trunk's `src/cut.json` (from `audio.transcribe`); a segment needing more time asks, trunk changes the cut. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Big captions sub-look's values into `src/look.md`, take-b the Text reveal and mask values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
