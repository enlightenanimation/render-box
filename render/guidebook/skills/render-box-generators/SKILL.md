---
name: render-box-generators
description: Choose between hosted SuperDirector generation, a direct provider such as MiniMax H3 and an engine pass. Use before making or editing a picture, shot, voice, sound effect or song. Check input roles, consent, price and provenance before spending.
---

# Choose a generator

For a continuing production, read `skills/render-box-worlds/SKILL.md` before the first trial. Reconcile the references, choices and every finished batch output against the saved version. Resume from its verified files.

## Hosted SuperDirector

Identify what may change and what must stay exact. For an engine pass, read its skill by path with `render_docs` and inspect `render_ops`.
When a required input or permission is known to be missing, explain what is needed before selecting a model.
For generation reuse this skill and send one anonymous brief to `gen_models`. Include the task and [input roles](providers.md#hosted-input-checks).
Count approved views as `referenceImageCount`, excluding masks, videos and endpoint frames. Use only an `available: true` model listing the exact mode.
If any input exceeds its limits, stop. Never drop references to fit.

- **Still likeness.** Compare eligible GPT Image and Gemini editors for `r2i`. Use current approved photos, strongest view first. Drop rejected bases and history.
  Keep existing pixels where possible. For a new pose, check age and likeness on one still before motion. For `inpaint` align one RGBA PNG mask to the first view.
- **New video.** Use `t2v` for text, `i2v` for a fixed opening, `first_last` for both endpoints or `r2v` for identity and motion references.
  Check both endpoints. A motion guide is a `reference_video`. Editing an existing shot needs `source_video`.
- **Voice.** Use `audio.tts` for a script. Separate original voice design, authorized variation and [consented cloning](providers.md#hosted-input-checks).
  To preserve an existing performance during cleanup or timbre conversion read [identity](../render-box-identity/SKILL.md).
- **Sound.** Compare stock and `audio.sfx` for effects. For a mix check `music.generate`. For editable notes, samples or stems read [sound synthesis](../render-box-sound-synthesis/SKILL.md).

Plan one result at final settings. Reserve drafts for film. Separate retries. Name the model, modality, mode, ordered aliases and any reused outputs.
Skip profile and quote calls while planning. Before quoting, recheck live model and mode support. Stop if either is unavailable.
For execution, show the exact `gen_quote` credits. After approval use `gen_start` with the unchanged request, `quoteId`, `confirmed: true` and a stable `idempotencyKey`.
Poll `gen_job`. Keep the output path, hash, receipt and watermark.

## Direct provider film pipeline

The H3 routes below use MiniMax H3 through a separate provider. Use the person's approved client. Keep the key out of worlds, inputs, prompts and logs.
Check [provider notes](providers.md) against the live provider before spending.
The film rules apply to every shot in this pipeline, including any hosted plate.
The USD examples below apply only to direct providers.

**Frames are film, not slides.** A generated frame carries the story by composition, performance, prop, light,
sound or cut, never by cards, panels, bullet lists, captions as content or web-page chrome. Text appears only as a
lit, in-perspective prop listed in `props.json`; titles and credits are made in the engine, never generated.

## Which route

| Route | Use it for | Model and mode |
| --- | --- | --- |
| A | exact blocking, repeatable characters, hard-sync props, titles | in-engine Cycles (`render-box-blender`); no generator |
| B | motion that must follow a previs camera path, time-lapses, lip-synced takes | H3 reference mode: images for identity, a previs clip for camera, an approved take as reference audio |
| C | a designed shot whose first and last frames are fixed | Omni first and last frame (3 to 10 s), or H3 first/last-frame mode (4 to 15 s) |
| E | an in-engine element over a generated plate | a generated plate (B or C) plus an engine pass composited with a depth matte |
| 2D | cut-out and drawn shots | in-engine (HyperFrames or ThorVG); generate only the art |

## Inputs

- The shot card (`shots/<id>.json`, `studio.shot.v1`): route, duration, lens, move, light kit, `depth_layers`,
  palette token, `diegetic_text`, `prompt`. The passed anchors `anchors/<id>_first.png` and `_last.png`.
- The reference pack per character (front, three-quarter, full body) and the location plate: the same files every shot.
- For route B: the previs clip as MP4 H.264 with audio stripped, 2 to 15 s (cut to 3 s for Omni), probed first.
- For speech: the line object (`render-box-speech`'s `line.json`) and the frozen voice spec.
- `brief.json`'s `cost_cap_usd`, and the ledger `spend.json` from [`spend.json`](spend.json).

## Artefacts

- `shots/<id>/c<k>.mp4`, `voice/<line>/take_<k>.wav`, `anchors/<id>_<first|last>.png`: the downloaded outputs.
- Beside each, `<name>.provenance.json` from [`provenance.json`](provenance.json): provider, model, mode, the prompt
  file and its sha256, every input with its sha256 and role, the request body without secrets, task id, times,
  output sha256 and bytes, quoted and charged cost, approval reference, watermark.
- `<name>.prompt.txt`, written from a skeleton in [`prompt-skeletons.md`](prompt-skeletons.md).
- The stage record's `receipts` entry for each output: `op: "outside.<provider>.<mode>"` (for example
  `outside.google.first_last_frame`), `op_version: <model id>`, `call_id: <sha256 of the provenance file>`, then
  `provider`, `model`, `provider_job_id` and `pinned_sha256` (the output's sha256), so the kit's validator accepts it.

## The loop

1. **One mode per call.** Read the card's route. An H3 call is first/last-frame **or** reference, never both; an
   Omni reference video applies to new generations only. Give every reference one job and say what not to copy.
2. **Prepare and probe inputs** with `media.probe`: image sides 256 to 5,760 px and aspect 2:5 to 5:2 for H3; clips
   MP4 H.264 within the size and length limits (`media.transcode {container: "mp4", video: "h264", audio: "none"}`
   where the engine has an H.264 encoder, else encode on your own machine).
3. **Write the prompt** from the skeleton for the mode. It states lens, light kit and the three depth layers, the
   one action and the one camera move, the duration in seconds, the locked wardrobe phrase verbatim, and sound.
   Lint it: the not-slide prompt lint fails the whole words slide, card, title, label, caption, panel, layout, UI,
   infographic, poster and grid, even in a negative, and any quoted string not listed as diegetic text. Write
   negatives as "no written words or lettering anywhere, no overlays, no borders". Run the kit's prompt lint: set
   the card's `prompt` to the prompt text and call `argv: ["not-slide", "not_slide.json"]`; its report row
   `lint.prompt` is a blocker, so a hit fails before any spend.
4. **Cost it before you ask.** Estimate = output seconds x the tier's rate x candidates (plus reference seconds on
   H3). Add it to `spend.json` as `pending`; if spent plus pending passes `cost_cap_usd`, stop and ask. Show the
   person the set and its total; one yes covers that set as shown, nothing more. No anchor has passed: no video spend.
5. **Draft cheap.** H3-Lite 480P or Omni 360p, three candidates, each 1 to 2 s longer than the cut needs for handles.
6. **Submit, poll, download at once, hash.** Write the provenance file and move the ledger line from `pending` to
   `charged` with the provider's figure. Strip generated audio unless the shot is a lip-synced take; generated audio
   is reference only. Slots: no provider page this project read publishes a concurrent-task limit for these modes
   (`providers.md`), so use the slots your host client sets, else at most two tasks in flight per provider, and back off on a 429.
7. **Measure every candidate** before anyone looks: duration within 1 frame of the request (`media.probe`); conform
   the frame rate to the card with `ffmpeg.run` (`-vf fps=24`); frame 0 and the last frame against the anchors
   (`sheets side-by-side`); camera move against `camera.json` and pose and identity checks
   (`render-box-vision-measure`); the not-slide pixel checks (`argv: ["not-slide", "not_slide.json"]`, the spec
   `{schema: "studio.not_slide_in.v1", card, props, video, depth?}`); a 12-frame contact sheet (`sheets contact`,
   burned timecodes and a sidecar).
8. **Gate the draft, then finish one.** Regenerate only the accepted candidate at the final tier (H3 768P or 2K,
   Omni 720p or 1080p) with the same inputs and prompt, and measure it again: a final can drift from its draft.
9. **Re-route on repeated failure.** After three failed candidates on a route, move the shot (B to C, C to E, E to A)
   with a WHERE, PROBLEM, CHANGE, KEEP note on the card.

**Lip-synced takes (route B).** Send the approved take (2 to 15 s, 15 s in all) as `reference_audio`, identity on
image references, one speaker per 3 to 5 s block, medium close-up or closer with the mouth visible. Replace the
generated audio with the approved take in the edit, then measure the mouth curve against the take's RMS
(`render-box-vision-measure`): best lag within ±1 frame. Omni takes no audio, so a speaking face goes to route B
or E, or the line plays off-face. **Speech** takes follow `render-box-speech`: six to eight a line, varying only
style wording and seed. **Images**: one frame a call, the same references for every shot of a sequence.

## The gate

- **Numbers first:** duration, frame 0 and last frame against the anchors, flow against `camera.json`, identity,
  pose, and the not-slide checks `pixel.ocr`, `pixel.rectangle`, `pixel.depth` and `pixel.static` (any `lint.*` fails
  before a vote). A shot over its cost line fails too.
- **Reviewers** (three families, none the generator's own family) see the contact sheet, the side-by-side with the
  anchors, the neighbouring shots' last and first frames, and the card. They score match to the card, continuity
  and artefacts (extra fingers, melting, invented text, flicker), and answer the slide question: "photographed or
  painted scene with depth, or slide, web page or UI?"
- **Pass:** best of 2 or 3 candidates with 2 of 3 votes and every criterion at 4 or more; the slide verdict follows
  the kit's not-slide decision table (`decide`: one slide vote with no pixel check hit passes, with one check hit it
  escalates, two slide votes fail).

## Rules that matter most

- **Colour space.** Generated plates and video (routes B, C and the plate in E) arrive display-referred Rec.709/sRGB:
  never put them through an OCIO or AgX view. Cycles renders go to display-referred AgX first; then every plate is
  matched to them with one CDL or LUT in display space, the same grade for every route.
- **No yes, no call.** Paid calls need the person's approval of the set and its total; a cap hit stops the run.
- **Provenance or it did not happen.** An output with no provenance file is not used: you cannot redo or license it.
- **No real people, no imitation.** No real person's face or voice as a reference, voice or likeness, and no brand,
  franchise or named studio as a style to imitate: describe the look in plain terms (palette, line, light, lens).
- **The request is authoritative for time.** Durations in the prompt are budgets; the request's value and the probe decide.
- **Keep the keys out.** Request bodies in provenance files have every credential removed.

## Worked example (prices as read on 27 November 2026)

Shot S07, route C, a 6 s cut. Drafts on Omni 360p at 7 s each: 3 x 7 x $0.023 = $0.48. The final at 720p, 7 s:
$0.49. Total $0.97 against a $120 cap with $31.40 spent: approved as one set. Candidate 2 measured 7.00 s, frame 0
matched the first anchor, flow r 0.96, identity 0.58, no OCR or rectangle hit; votes 4, 4, 5. The 720p final drifted
in the last second (left forearm CV 0.14 from frame 150), so its last 0.5 s fall in the handle and the cut ends on
frame 144. Ledger after: $32.37 spent.

## Do not

- Mix first/last frames with reference inputs in one H3 call, or describe a camera move that a reference clip carries.
- Burn titles, captions or interface into a generated frame; make them in the engine, if at all.
- Leave an H3 link undownloaded, or regenerate an approved output "the same way": keep the bytes.
- Spend on video before the anchors pass, or on a final before the draft passes.
