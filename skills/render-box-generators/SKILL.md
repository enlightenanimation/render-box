---
name: render-box-generators
description: "Choose between hosted SuperDirector generation, a direct provider such as MiniMax H3 and an engine pass. Use before making or editing a picture, shot, voice, sound effect or song. Check input roles, consent, price and provenance before spending."
---

# Choose a generator

## Hosted: frontier first

On the hosted SuperDirector service the connector carries frontier generative models for pictures, video, speech,
sound and music beside the Render Box operations. Where a step's maker decision is `generator first` or `mixed`
(the project skill's Loop says which), climb this ladder:

1. **One shot on a frontier model.** Ask `gen_models {brief, modality, referenceImageCount}` live, with the step in
   plain words and the role of every input. Take the newest listed model that has the exact mode (the highest
   version of its family), unless an older one has a named advantage for this step (a longer duration, more
   reference views, a mask, transparency, typography). Send the references the step needs, in one call. Judge the
   result with the same measured checks as any render (Loop step 5); a generated clip gets no easier gate.
2. **Edit or repair.** When the one shot nearly passes, fix what failed instead of starting over: a hosted edit
   mode (video edit: edit, relight, object swap, multi turn; image edit: r2i, inpaint), then Render Box
   operations on the result: whole-video fixes, voice alignment, cut, type, grade, mix.
3. **Replace.** When two edits fail on the same check, or the step must be exact (see below), make it by the code
   route the project skill and the grid cell name.

On the open engine alone, with no hosted connector, the code route is rung 1.

**Stays code first when hosted.** Anything that must be true or exact: charts and data, maps and routes, print
sheets and dielines, type and titles, measured simulation, product screens and UI, CAD and parts, labels a model
could misspell. A generator may still make a background or a texture there; the true part is code.

**Never a still made to talk.** To make a character speak, generate the performance: head, eyes, shoulders and
hands move with the words. A portrait with animated lips reads as fake. Lip-sync operations only repair words on
footage that already moves. For a recurring character make the character sheet first.

**The chains.** [Character sheet from references](../render-box-character-sheet-from-references/SKILL.md) (a 360
degree turnaround video speaking varied lines, pulled into views, expressions and a voice card),
[natural talking head](../render-box-natural-talking-head/SKILL.md),
[storyboard from the sheet](../render-box-storyboard-from-character-sheet/SKILL.md),
[shots from the storyboard](../render-box-shots-from-storyboard/SKILL.md),
[b-roll and plates](../render-box-broll-and-plates/SKILL.md) and [voice and music](../render-box-hosted-voice-music-and-effects/SKILL.md).

For a continuing production, read `skills/render-box-worlds/SKILL.md` before the first trial. Pin the approved references and creative instructions. Track each batch job and review separately against that version. Keep generated results out of source storage unless deliberately selected as a reusable input. A Render Box recipe runs an installed operation. Generator calls remain separate.

## Hosted SuperDirector

Identify what may change and what must stay exact. For an engine pass, read its skill by path with `render_docs` and inspect `render_ops`.
When a required input or permission is known to be missing, explain what is needed before selecting a model.
For generation reuse this skill, check saved Canvas `character` and `set` packs first (apply the full approved pack whole, never hand-picked subsets), and send one anonymous brief to `gen_models` with an explicit `modality` and exact `referenceImageCount`. Include the task and [input roles](providers.md#hosted-input-checks).
Count approved views as `referenceImageCount`, excluding masks, videos and endpoint frames. Use only an exact live `available: true` model ID returned by `gen_models` listing the exact mode.
Send every approved reference image and reference video together in one request, up to the model's limits (for example Omni `r2v` accepts up to 6 reference images + 3 reference videos): more references give the closest likeness and motion ([why, and a worked 360](references.md)). If any input exceeds its limits, stop. Never drop references to fit. For clean video plates or shots without baked typography, include `"no captions, no subtitles, no on-screen text"` in the prompt. Keep generated outputs outside world source trees unless explicitly adopted as a reusable source asset. A public YouTube clip comes in as a reference by `media.fetch` with its 11-character video_id: yt-dlp 2026.12.12 (with yt-dlp-ejs 0.9.0, its YouTube player-script solver) fetches `out/video.mp4` and `out/info.json`.

- **Still likeness.** Compare eligible GPT Image and Gemini editors for `r2i`. Use current approved photos, strongest view first. Drop rejected bases and history.
  Keep existing pixels where possible. For a new pose, check age and likeness on one still before motion. For `inpaint` align one RGBA PNG mask to the first view.
- **New video.** Use `t2v` for text, `i2v` for a fixed opening, `first_last` for both endpoints or `r2v` for identity and motion references.
  Check both endpoints. A motion guide is a `reference_video`. Editing an existing shot needs `source_video`.
- **Voice.** Use a hosted speech model for a script (`gen_models` lists the live ones; there is no Render Box operation for it). Separate original voice design, authorized variation and [consented cloning](providers.md#hosted-input-checks).
  To preserve an existing performance during cleanup or timbre conversion read [identity](../render-box-identity/SKILL.md).
- **Sound.** Compare stock and a hosted sound-effect model for effects. For a mix check a hosted music model (`gen_models` lists both). For editable notes, samples or stems read [sound synthesis](../render-box-sound-synthesis/SKILL.md).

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

The inputs, artefacts, the generation loop, the gate, the colour and provenance rules, a worked example and the
things not to do are in [direct-provider.md](direct-provider.md). Read it before the first direct provider call.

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

**Model choice: newest first.** Each operation row in `render_ops` lists its models with the date each was first published, newest first. Take the newest that fits the licence and size rules; an older one only for the advantage its entry names (`older_wins_when` in `docs/index/model-groups.json`: a vertical task, a measured quality edge, size or speed). The dated list is in what is inside (`docs/ml-models.md#models-by-first-publication-newest-first`).
For hosted models, prefer the newest `available: true` model that lists the exact mode; when `gen_models` shows a model's first publication date, compare by it.
