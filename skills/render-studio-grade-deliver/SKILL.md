---
name: render-studio-grade-deliver
description: Give a finished cut one display-space grade across every route (in-engine renders and generated video alike), conform it at full size with the locked mix, encode the deliverable, and rerun every gate on the delivered bytes. Load it after the mix is locked, and whenever the cut, the mix or a shot changes after delivery.
---

# Grade and deliver (stage 19)

**Stage 19, id `grade-deliver`.** From `render-studio-mix` (the locked master); hands to `render-studio` (the film is delivered; the owner approves it).

Read `render-box` first for the call flow and formats. This stage matches every shot to one look, conforms the locked cut at full size with `master.wav`, encodes the file people will watch, and proves that file, not an earlier render, passes every check. A check that passed upstream is run again on the delivered bytes.

**Frames are film, not slides.** The grade never adds cards, panels, bullet lists, captions-as-content, lower thirds or web-page chrome. No `drawtext`, `subtitles`, `ass` or `tile` on a frame except the one title card and one credit card (under 8 s together). Picture and sound carry the story; subtitles, if the brief asks, ship as a sidecar file.

## Inputs

- `edit/r3.otio` (locked), every approved shot at full size with its receipts, `master.wav` (locked, 48 kHz float).
- `look/colour_script.json` (`targets` per card `colour_target`: luma p2 and p98, hue), shot cards with any `exempt`.
- `brief.json`: 1920 by 1080, 24 fps, frame count, −16 LUFS, −1 dBTP, delivery container, any requested camera defects.
- The studio kit (`kit.kit_inputs()`) for `picture`, `sheets <kind>`, `not-slide` and `mix-gate`. A check whose tool
  is missing is `not_measured`, which fails delivery.
- VMAF (`/opt/tools/bin/vmaf`, libvmaf 3.2.1) and OpenColorIO, on the open and the hosted image. Where a host lacks
  them, D03 is `not_measured` and delivery fails.

## Artefacts

| File | What it is |
| --- | --- |
| `grade/<scene>_<group>_match.json` | ASC CDL fitted by [grade.py](grade.py) for one source group (route A renders, route C clips) to its scene's reference |
| `grade/look.json`, `grade/<scene>_<group>.cube` | The film's one look CDL, and per scene and group the match and look baked into one 33-point LUT |
| `grade/master.mkv` | Full-size conform: FFV1 picture, PCM 24-bit `master.wav`, every frame of the brief |
| `deliver/final.webm` | VP9 and Opus (the open image's default); `deliver/final.mp4` with H.264 and AAC when the brief needs MP4: on the hosted Render Box, and on the open image only where it has OpenH264 |
| `deliver/qc_report.json` | D01 to D09, from [qc_report.json](qc_report.json), each pointing at the report that holds its numbers |
| `deliver/sheets/` | Contact sheets at three densities, scopes and side-by-sides, with timecode burned in |

## Loop

1. **Tone-map once per source.** Route A Cycles shots are rendered through Blender's AgX view to display-referred
   frames, once. Generated clips (routes B, C, E plates) are already display-referred: read their tags with
   `media.probe` and convert any non-709 clip with `colorspace` or `zscale` (both on the `ffmpeg.run` allowlist).
   Never put generated video through AgX or ACES, never inverse-tone-map it, never apply two view transforms.
2. **Pick one reference per scene and light state** (a day room and the same room in the power cut are two): a
   generated shot of that state when it has one, because it cannot be re-rendered. Match only within a state; across
   states the per-shot `colour_target` alone decides (D07), so a power-cut shot is never pulled toward a day shot.
   A state with one source group needs no match. Sample the same moments from the reference and each other group of
   that state with `video.frames {video, times: [...], format: "png"}`: 3 frames a shot (start, middle, end), plus a
   skin patch and a key-object patch box per pair.
3. **Fit the match:** `sandbox.run {runtime: python, entry: grade.py, argv: ["fit", "fit_spec.json"]}`. It fits per
   channel slope and offset to the 5th to 95th percentile spread and black level, one power to the luma median, and
   saturation to mean chroma, then reports G01 to G05 before and after. Read `out/cdl.json` and `out/report.json`.
4. **Bake:** `argv: ["cube", "cube_spec.json"]` with `{cdls: ["<group>_match.json", "look.json"]}` writes
   `out/grade.cube` (red changes fastest). Keep `look.json` small: one slope, offset, power and saturation for the film.
5. **Apply and conform** in one `sandbox.run {runtime: bash}` entry (ffmpeg from PATH, because the camera defects
   below use filters `ffmpeg.run` does not offer; a graph of `trim`, `lut3d` and `concat` alone may run as
   `ffmpeg.run` with each `.cube` staged as an input): the R3 graph from the edit stage at full size, with
   `lut3d=file=<scene>_<group>.cube:interp=tetrahedral` after each shot's `trim`, `master.wav` muxed, written as
   `-c:v ffv1 -c:a pcm_s24le grade/master.mkv`. Camera defects only when the brief asks: grain `noise=alls=6:allf=t:
   all_seed=7`, handheld drift from a `crop` whose x and y follow slow sines, exposure steps with `exposure`, each with
   a fixed seed recorded in the stage record.
6. **Measure the grade** on graded frames (`video.frames` from `grade/master.mkv`): `grade.py check` against each
   state's reference frames (G01 to G05, pairs within one state only); the kit's `["picture", "picture.json"]`
   with `video`, `shots` and `look/colour_script.json` (`colour_*:<shot>` per shot), plus `light` where the score
   drives a light (`hue_follow`);
   `["sheets", "scopes", ...]` (log luma waveform and RGB histogram) and `["sheets", "side-by-side", ...]`
   reference against each group. Adjust the match or the look, one number at a time, and re-run.
7. **Encode:** `media.transcode {input: "grade/master.mkv", container: "webm", video: "vp9", audio: "opus", crf: 30,
   audio_rate: 48000, audio_bitrate_k: 192}`. If the brief needs MP4: `{container: "mp4", video: "h264", audio: "aac",
   crf: 18, audio_rate: 48000, audio_bitrate_k: 192}` on the hosted Render Box (x264), or the same with
   `video_bitrate_k: 12000` in place of `crf` on an open image that has run `enable-openh264`. A `NOT_IN_IMAGE`
   refusal means deliver the WebM. Check the colour tags with `media.probe`.
8. **Run every gate on the delivered bytes** (D01 to D09), all started in one message: `media.verify {file,
   width: 1920, height: 1080, fps: 24, duration_s: 75, duration_tolerance_s: 0.042, audio: "required"}`;
   [qc_deliver.sh](qc_deliver.sh) as one `sandbox.run` with `items`, one 10 s window each, for frame counts and VMAF
   against `grade/master.mkv`; `mix-gate` with `"delivery"` set; `not-slide` on the delivered frames; the edit stage's
   `detect_cuts.sh` and `edit_check.py` on the delivered file; `picture` (colour and `hue_follow`) and `grade.py check` again.
9. **Contact sheets at three densities,** from frames of the delivered file, with `["sheets", "contact", ...]`:
   16 tiles for the whole film, one tile a second (five sheets of 16 for 75 s), and a `cut-strip` for every cut. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what is blender.render good for and not for"}`; `docs_list {q: "limits of blender.render"}`.

## Apply a finished LUT in one call

`ffmpeg.run` refuses `curves`, and takes `lut3d` only on a `.cube` the call stages as an input. To put a finished grade on a clip, stage the file as an input and call `video.grade {video, lut: "grade/<scene>_<group>.cube"}` (or `curve` with a Photoshop `.acv` file); `strength` below 1 mixes the grade over the original, and `interp: "nearest"` keeps a hard-step palette LUT hard. It writes `out/graded.mp4` with the sound kept. The LUT must match the clip's colour space; compare before and after with `measure.visual`. For a colour-managed conversion, bake it first: `color.ocio_lut {transform: ["<from>", "<to>"]}`
writes `out/ocio.cube` from an OpenColorIO config (a staged `.ocio` file, or a built-in one) and lists the config's
colour space names in `out/ocio.json`; then `video.grade` applies that cube.

For a film-stock look without a LUT file, `image.film_look` computes one of eight looks as a .cube and applies it to a still, or with `video` to a whole clip in one call (each frame its own grain draw, sound kept), with grain and halation; `measure.grade` returns any frame's black and white points, clipping, saturation and balance with its scopes, and the change against a reference frame. For a poster or a print, `image.print_export` applies the grade's .cube in float and writes a 16-bit TIFF or PNG with its dpi, so a squeezed range does not band; its report counts the levels kept. To hand a press its colour, pass the printer's ICC profile as `output_profile` (RGB or CMYK; no profile is bundled): LittleCMS converts from `source_profile`, else the picture's embedded profile, else sRGB, with `intent` (perceptual by default, or relative, saturation, absolute) and `black_point` compensation, embeds that profile in the file, and reports `out_of_gamut_share`, the share of pixels the printer cannot reach. Not yet run on a hosted machine.

## Gate

- **Numbers.** D01 media.verify `passed` (full decode of the first video and first audio streams when present). Check
  any additional delivery tracks separately. D02 delivered frames equal the master and the
  brief exactly. D03 VMAF against the master: each window's mean at least 93 and 1st percentile at least 85. D04
  `mix-gate` delivery checks B01, B02, B03, B14, B19, B20. D05 `not-slide`. D06 `edit_check.py` E01 on the delivered
  cuts. D07 colour targets per shot (exemptions only as declared on the shot card), the only check across scenes and
  light states. D08 G01 to G05, within one scene and light state: mean luma within
  0.02, 5th, 50th and 95th percentiles within 0.03, black (0.5th percentile) within 0.015, smoothed hue histogram
  correlation at least 0.9 (`not_applicable` when either frame has under 1% of pixels above 0.15 saturation, as dark
  or grey shots do), skin patch CIEDE2000 at most 4. D09 hue follow, where the score drives a light. These are
  starting values: calibrate them on the first films and record changes in `lessons.md`.
- **Vote** (a lock: 3 of 3). Three voters from different families see the three contact-sheet densities, the scopes,
  the side-by-sides and `qc_report.json`. Questions: does any shot read as a different film (colour, contrast, grain);
  is every frame a photographed or painted scene with depth, not a slide, web page or UI; does the ending image hold.
- **Human.** The owner's final review of the delivered file; the gate records `human.approved_by`.
- **On fail.** A grade or encode number: fix here and re-encode. Anything else goes to its stage with
  `fix.earliest_stage`: cuts to `edit-r3`, audio to the mix, a slide-like or broken frame to the shots stage.

## Rules

- **One tone-map per source, one grade for the film.** Generated video is display-referred; Cycles is scene-referred
  until its view transform. Grade only in display space, so nothing is tone-mapped twice.
- **Match to the shot you cannot re-render, within its light state.** Renders move to the generated reference of the
  same scene and light, never the other way, and never across states.
- **Per-shot targets, never global limits.** A power-cut night is meant to crush blacks; its `colour_target` says so.
  Without one, night interiors sit at display luma 0.12 to 0.22 on average with the 1st percentile at 0.01 or more.
- **Only the delivered bytes count.** An encode can clip true peak, drop frames or shift colour tags; prove the file.
- **Measure colour, never eyeball it.** A model cannot judge colour from a picture reliably; G01 to G05 decide.

## Worked example: a 75 s film, 1,800 frames

Day-room reference: route C shot S07. Route A shot S03 (same room, same daylight) before matching: mean luma 0.27
against 0.19, 5th percentile 0.06 against 0.03, skin CIEDE2000 7.8. Fitted match: slope 0.82, 0.80, 0.78, offset
−0.012, power 1.08, saturation 0.90. After: mean 0.195, 5th percentile 0.034, 95th within 0.02, hue correlation 0.93,
skin 2.6. Shot S15 (the power cut, its own light state, all route A) has no pair to match: `colour_target` (p2 0 and
p98 79 in levels) alone decides, and its crushed black passes D07. Delivered WebM: media.verify passed, 1,800 frames in both
files, 75.000 s. VMAF windows: worst mean 94.1 (the dark 40 to 50 s window), worst 1st percentile 86.3. D04: −16.1
LUFS, true peak −1.3 dBTP after Opus, LRA 8.5. Votes 3 of 3; the owner approved the delivered file.

## Do not
- Do not take a learned grade or invented pixels on trust (hosted Render Box only): keep a `video.grade_match` LUT only
  where `mean_lab` lies between the shot's and the reference's (the hosted image holds it to the `strength` asked; on
  an older image send 0.3, 0.5 and 1), and look at every frame
  `video.interpolate` or `video.upscale` makes.
- Do not grade scene-linear EXRs and display-referred clips in one pass, or push generated video through AgX.
- Do not deliver a file whose checks ran on an earlier render, or with any `not_measured` line.
- Do not burn in subtitles or titles beyond the one title card and one credit card.
- Do not rely on tools outside the image: DaVinci Resolve and film-emulation programs are not installed; the image's
  FFmpeg has no libvmaf filter (use the `vmaf` tool); the open image has no HEVC encoder.

Lessons from failed gates are in [lessons.md](lessons.md); sources and licences in [SOURCES.md](SOURCES.md).

More in this folder: [`field-notes.md`](field-notes.md) (notes from published guides), [`lane-color-grading.md`](lane-color-grading.md) (color grading: today and not available yet).

Procedure in the world tree: `procedure.md` beside this page.
## A named film stock (color.film_lut, then video.grade)

When the look names a stock (Vision3 250D printed on 2393, Portra 400, Eterna 500), bake it with `color.film_lut` color.film_lut runs spectral_film_lut 0.18.14 on numba, whose compiler is llvmlite, in its own venv.
(`stocks`: [negative] or [negative, print]; `input`: the footage's encoding) and apply `out/film.cube` with
`video.grade` (`lut`), instead of hand-tuning curves toward a memory of the stock. Grade exposure and white balance
first, at the LUT's `exposure` and `kelvin`, not after it. Check: `out/film.json`'s `ramp_largest_fall` is 0 and its
`mean_distance_from_identity` is the look's strength; compare two candidate stocks by that number and a still of each,
then keep one. Pitfalls: a LUT built for ITU-R BT.709 on log footage crushes it (name the log encoding); a stock LUT
adds no grain, halation or weave (add those after, with `image.film_look`).
