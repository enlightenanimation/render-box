---
name: render-studio
description: Run a staged studio production on Render Box, from brief to delivery, and pick the next stage, its route and its skill. Load this first for any narrative short; for every other production kind (hand-drawn 2D, anime, cut-out, stop motion, motion graphics, live action, VFX shots, LED-wall virtual production, real-time cinematics, commercials, music videos, explainers, archviz, product viz, game art, print, data desks) open its pipeline page in docs/pipelines, then the stage skill each stage names.
---

# The studio pipeline (router)

**Each production kind has a pipeline in `docs/pipelines/`.** This router runs the 3D film; `stages.md` maps its 15
studio stages onto the driver stages below, and each stage skill's `kinds.md` covers the other kinds.

For a source-only project, use `render-box-worlds` and keep stage results and gate records in separate storage. Reuse the applicable stage guidance. The following driver workflow requires its own legacy layout.

A film is made in stages. Each stage writes named files, then a gate decides whether those files may
feed the next stage. This skill gives the order, the routes for shots, the rerun rule and which skill to load. Read
`render-box` and `render-box-worlds` first for calls and worlds, `render-box-studio` and
`docs/agents.md#the-studio-kit` for the studio kit, and `render-studio-gates` before the first gate.

**Owner rule: frames are film, not slides.** No cards, panels, bullet lists, captions-as-content or web-page chrome on
any frame. Picture and sound carry the story. Text appears only as a lit, in-perspective prop listed in `props.json`,
plus at most one title and one credit card, under 8 s together. Every picture gate asks the slide question; a lint
problem fails before any vote, and pixel checks combine with the slide votes (`render-studio-frames-are-film`).

## Inputs and records

- A separate driver store for the film. Keep `request.md` and `brief.json` with the working instructions.
- `pipeline/graph.json` (`studio.graph.v1`): every stage with its `needs`, `inputs`, `params`, `code` and `gate`
  (`kind`: `checks`, `vote` or `lock`; `human: true` where a person must approve). A vote or lock ballot has a
  `mode`, `rubric` or `pairwise`; best-of-N is N candidates in one vote. Start from `graph.example.json` in this
  folder: two shots, `S01` on route A through previs, lighting and animation, `S14` on route C from its board to
  anchors and straight to shots (B and C shots have no animation stage).
- `inputs` are files the stage reads that no need produced (`request.md`); a need's outputs reach the stage through
  its approved record. Never list a stage's own outputs as its inputs, or every run changes its key. Put each stage's
  shipped check script at `pipeline/checks/<file>` and list it in `code`, so a changed checker reruns the stage.
  List the kit files a stage's gate runs in `code` too (`studio/mix_gate.py` for the mix) and pass
  `code=kit_code_map` (`{f["name"]: f["sha256"] for f in kit.kit_inputs()}`) to `plan`, `stage_keys` and `run`:
  a changed kit threshold then reruns exactly the stages that use it. `assets-matte` needs every `previs-<shot>`.
- Per stage, `pipeline/targets/<id>.json` (`studio.targets.v1`, named by the graph as `gate.targets` and written
  before the stage first runs), `pipeline/stages/<id>.json` (`studio.stage.v1`, with the stage's own verdict) and
  `pipeline/gates/<id>.json` (`studio.gate.v1`, signed by the driver). Two records a stage: keep a world under about 2000 pipeline paths (a version holds 2048
  files); split picture and sound into department worlds for long films.
- **Stage ids** are 1 to 64 of `[a-z0-9_-]` (the driver refuses others). A per-shot stage is `<stage>-<shot>` with
  the card's id in lower case (`boards-s08` for card `S08`); files keep the card's spelling (`boards/S08.png`).

## Stage order

Numbers are order only. (L) = lock: 3 of 3 voters. (O) = the owner approves too.

| # | Stage id | Writes | Skill | Gate |
|---|---|---|---|---|
| 0 | `brief` | `brief.json`, `request.md` | `render-studio-brief` | checks |
| 1 | `premise` | `premise.json`, `ending_image.md`, `beats.json` | `render-studio-premise` | lock (mode pairwise) |
| 2 | `bible` | `characters/<id>.json`, `relations.json`, `timeline.json`, `world_rules.json`, `props.json`, `locations.json` | `render-studio-story-bible` | vote |
| 3 | `script` | `script/script.fountain` (or `.av.md`), `script/script.json`, `script/table_read/<line>.wav` | `render-studio-script` | lock |
| 4 | `theme-tempo` | `music/motif.mid`, `music/motif_plan.json`, `music/tempo_map.mid`, `curves/pitch_to_hue.json` | `render-studio-score-sound` | checks |
| 5 | `shot-cards` | `shots/<id>.json` (`studio.shot.v1`), `shots/targets.json` | `render-studio-shot-cards` | vote |
| 6 | `look-dev` | `look/style_preset.json`, `look/colour_script.json`, sheets, plates | `render-studio-look-dev` | vote |
| 7 | `boards-<shot>` | `boards/<id>.png`, `boards/<id>.json` | `render-studio-storyboard` | vote (3 candidates) |
| 8 | `animatic` | `animatic/animatic.otio`, `animatic/cuts.json`, `animatic/locks.json` | `render-studio-animatic` | lock (O) |
| 9 | `previs-<shot>` | `previs/previs.blend`, `previs/camera/<id>.json`, clay frames, depth | `render-studio-previs` | vote |
| 10 | `assets-matte` | `assets/<id>/<id>.glb`, `matte/<id>/plate.png`, rigs | `render-studio-assets-matte` | vote |
| 11 | `lighting-<shot>` | `lighting/lit.blend`, `lighting/ref/<id>_first.png`, reports | `render-studio-lighting` | vote |
| 12 | `anchors-<shot>` | `anchors/<id>_first.png`, `anchors/<id>_last.png` | `render-studio-anchors` | vote, before any video spend |
| 13 | `voice` | `voice/<line>/take_<k>.wav`, `voice/<line>/pick.wav`, `voice/<line>/pick.json`, `voice/spec/<char>.json` | `render-studio-voice` | vote |
| 14 | `animation-<shot>` | caches, `face/<id>/mouth.json`, `face/<id>/mouth_frames.json` (routes A, E, 2D) | `render-studio-animation` | vote |
| 15 | `shots-<shot>` | the shot file and its provenance receipt | `render-studio-shots` | vote (2 candidates, 3 for acting) |
| 16 | `edit-r<n>` | `edit/r<n>.otio`, `edit/cuts.json` (`studio.cuts.v1`) | `render-studio-edit` | vote (mode pairwise); R3 is the picture lock, lock (mode pairwise) |
| 17 | `score-sfx` | `sound/cues.json` (`studio.cues.v1`), `music/<cue>.mid`, `music/score.mid`, `music/detune_curve.json`, `stems/music.wav`, effects, ambience | `render-studio-score-sound` | B15 to B18, vote |
| 18 | `mix` | `stems/dialogue.wav`, `transcripts/dialogue_dry.json`, `transcripts/master.json`, `master.wav`, `mix_report.json` | `render-studio-mix` | lock (O), B01 to B24 |
| 19 | `grade-deliver` | `deliver/final.webm`, `deliver/qc_report.json` | `render-studio-grade-deliver` | lock (O), every check rerun on delivered bytes |

`render-studio-frames-are-film` is loaded by every stage that makes pictures. Previs runs only for route A and E
shots and for any shot with a moving camera; a static route B or C shot goes from its board to its anchors.

**2D variant.** `assets-matte` becomes layered cut-out art (at least 3 depth planes, 9 mouth sprites); `animation` is
a pose list per shot (time, pose, hold, ease); `shots` render through HyperFrames pages (`web.capture`) or ThorVG from
`sandbox.run` (light set, on the open and the hosted image). Grease Pencil is out: it renders
through EEVEE or Workbench, which are not offered.

## Routes for `shots`

| Route | How | Use it for | Needs |
|---|---|---|---|
| A | Cycles on CPU, `blender.render` (clay at 16 samples or fewer with `blender.preview`) | macro, props, the camera move that must match previs | previs, lighting pass |
| B | MiniMax H3 with reference images, a reference video and, for lip-synced takes, reference audio (outside the image) | lip-synced takes, time-lapse | anchors, voice take |
| C | Gemini Omni from a first and a last frame (outside the image) | wides, hands, back views of people | anchors |
| E | An in-engine element over a generated plate, with a depth matte | an in-engine character or light in a generated room | anchors, previs, matte |
| 2D | HyperFrames, or ThorVG cut-out | the 2D variant | rig, pose list |

Pick by risk: identity drift is the top failure of B and C, so keep their faces medium size or smaller, and move a
drifting character's shots to E or A. Every generated shot carries a receipt (`op`, `provider`, `model`,
`provider_job_id`) in its stage record.

## Loop

1. **Plan.** `driver.plan(graph, store, keyring, kit_code_map)` (studio kit, driver side: `from render.studio import
   driver`) answers `{stage: reason}`: `new`, `key_changed`, `upstream_changed`, `gate_missing`, `gate_failed`,
   `gate_unsigned` or `forced`. Stages it does not list are reused. Read a listed stage's gate file with
   `world_files {world_id, version, path}`.
2. **Pick.** Run the first ready stage, or every ready stage at once up to 8 (the engine holds 8 calls in flight per
   workspace). A stage whose need has no passing gate is `blocked`: do not start it.
3. **Make.** Load the stage and style skills. Keep stage results in job storage. For editable source changes only, use
   `world_change {world_id, write, if_version}`. Read the head first. On `WORLD_MOVED`, reread and merge.
4. **Gate.** Run the gate from `render-studio-gates`: numbers first, then the vote. The driver signs the gate file.
5. **On pass**, go to 1. **On fail**, retry the same stage up to 2 times with the gate's fix note, then bounce to the
   gate's `fix.earliest_stage`, which must be an ancestor. A change already tried escalates; a stall bounces at once
   (`render-studio-gates`, No repeat). After 2 bounces, or 2 votes in a row with no majority, stop that branch and
   escalate to the owner with the vote table.
6. **Prove what ran.** After any rerun, `driver.assert_ran(report, expected, keys_before, keys_after)` must name no
   extra and no missing stage (`driver.stage_keys(graph, store, kit_code_map)` gives the keys).

`driver.run(graph, store, keyring, run_stage=..., run_gate=..., code=kit_code_map, max_retries=2, max_bounces=2,
max_parallel=8)` does 2 to 5 for you; your `run_stage` returns `{outputs, receipts, verdict, remaining_defects}`. The keyring path comes only from `--keyring` or `STUDIO_KEYRING`; it never enters a world or a sandbox. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what is audio.line_check good for and not for"}`; `docs_list {q: "limits of audio.line_check"}`.

## The rerun rule

A stage's key is the digest of its inputs, params, code and the approved record digest of each stage it needs. When a
key changes, that stage and everything downstream of it rerun; nothing else does. A failed gate reruns only its own
stage. A bounce writes the fix note into the target stage's `params.fix_notes`, so its key changes and its descendants
rerun. Reopening `edit-r3` (the picture lock) invalidates `score-sfx`, `mix` and `grade-deliver` only.

## Checks this skill owns
- `dag.assert_ran`: the stages that ran equal the expected set, and no reused stage's key changed.
- `gate.signed`: every gate a stage relies on verifies (`records.gate_passes`: signature, stage, `approves` equals
  the record digest, verdict `pass`, owner approval present where `human.required`).

## Worked example: *Out of Tune* (75 s, 22 shots)
Routes: A 9 shots (hammer and string macro, tuning pin, speaker light, humidifier vent, night interior), C 8 (Mara:
wides, hands, back views), B 2 (days passing), E 3 (the AI's light over a generated room). Route C shot `S14` fails
its gate twice: Mara's face drifts from frame 61 (identity 0.19 below her median). The fix note names `anchors-s14` as
the earliest stage, so the driver writes the note into its `params.fix_notes`. `driver.plan` then lists `anchors-s14`
(key_changed) and its descendants: `shots-s14`, `edit-r1`, `edit-r2`, `edit-r3`, `score-sfx`, `mix`,
`grade-deliver`. Eight stages; the other 21 shots and everything above the anchors are reused. `assert_ran` with that
list passes. If `assert_ran` names an extra stage such as `shots-s13`, that stage reads a file its graph entry does not
declare: fix `graph.json`, not the run. After the animatic lock, land fixes in per-shot stages: a fix that needs
`shot-cards`, `look-dev` or anything above the animatic reopens the lock and the owner's approval.

## Do not
- Do not start a stage whose need has no passing gate, and never sign, edit or back-date a gate file yourself.
- Do not regenerate a whole film to fix one shot; change the earliest file that is wrong and let the rule rerun.
- Do not pay for video before that shot's anchors pass.
- Do not put the keyring in a world, an input or a sandbox: the driver alone signs.
- Do not render a route on a tool this host lacks: `ops_list` says what runs; generators are outside the image.

**Studio kit.** The kit ships in this release as `render/studio/`: driver side `driver`, `records`, `store`, `votes`,
`kit`; sandbox commands `audio-sheet`, `lipsync`, `mix-gate`, `not-slide`, `picture` and `sheets <kind>`, run as
`sandbox.run {runtime: "python", entry: "studio_main.py", argv: [<command>, "spec.json"]}` with `kit.kit_inputs()` as
inputs. Upload the kit once per version and name it by path afterwards.

Procedure in the world tree: `procedure.md` beside this page.
