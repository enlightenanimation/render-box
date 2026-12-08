---
name: render-box-cinematic-short
description: Coordinate a short scene with people in it as a swarm on one world. Each stage is a branch of a world group (figures, directed voice, faces, motion, lit previs, board and animatic, sound, mix), gated by its ops' metrics and world_perf_check, merged with the typed merges and checked with world_render_diff. Start from the cinematic-short template and its plan. Use it when a scene of characters, dialogue and sound should come out of one consistent world.
---

# A cinematic short as a swarm

The template is `examples/cinematic-short/`: `world/` is version 0 of the world, `world/plan.json`
(`render.short_plan.v1`) the stages. You, the coordinator, own the trunk, the shared files and every merge. Each
member owns one branch and only the paths `owners.json` gives it. Read `render-box-worlds` for the verbs and
`render-box-merge` for a conflicted merge. The template needs the self-hosted engine's verbs, or Studio calling its
engine; the hosted Superdirector MCP has no `call_start {world}`, groups or merges.

**Owner rule: frames are film, not slides** (`render-studio-frames-are-film`). No captions, labels or panels on a
previs or lit frame; the board's captions live under its panels, never on a frame.

## Before anything runs

1. `python3 examples/cinematic-short/plan.py` must exit 0. It checks every ready call against this engine's op
   table, that every input is a template file or an earlier save, and that every save is its branch's. It prints
   each stage's machine time. A pending stage whose op has landed is named: write its calls, then run it.
2. Show the person that price and get `render_quote` for the largest calls (the lit frames). Ask for their yes
   before the first run whenever a quote is priced. Do not start a stage to find out what it costs.
3. Change the story in the template's files, never in a member's branch: the lines (the voice direction file), the
   casts, the scene's shots and lights, the panels and the cues. Then run `plan.py` again.

## Open the world and the group

- `world_create` with every file of `world/`. Then `world_group_open {world_id, name: "short", members}`, one member
  per ready stage, named as its stage id (`cast`, `voice`, ...). Its `brief` is the stage's `brief` and its calls;
  its `budget.machine_s` is the stage's price from `plan.py`, with a margin.
- A member whose stage `needs` another starts from the trunk after that stage is promoted, not from version 0. Open
  `cast`, `voice` and `sound` first, since they need nothing. Add members with `world_group_members` as their needs
  land: `face` after `voice`, `motion` after `cast`, `previs` after `cast`, `face` and `motion`, `board` after
  `previs`, and `mix` after `voice`, `sound` and `previs`.

## What a member does

1. Read its branch head. Each call is `call_start {op, params, world: {id: <branch>, version}}`. Named inputs are
   world paths, and a call marked `kit` also sends the studio kit (`kit.kit_inputs()`; see `render-box-studio`).
   Start calls with no dependency on each other in one message. Variants go as one call's items.
2. Save each output named in `save` with one `world_change {write, if_version, actor}` on its own branch. A save
   ending `/` is a folder (`out/frames/`).
3. Do the stage's `edits` on the shared files with `if_version`:
   - **voice:** the line clips' start and end in `perf/short/timeline.json`, from `audio.dialogue_time`'s timing report;
   - **face:** each lip-sync clip's `derived_from` sha256, from face-derive's report.
4. Read its gates: each named `metrics.json` or report has `verdict` pass, and `world_perf_check {world_id: <branch>,
   timeline}` passes where the stage names one. Write `verdict.json` at the branch root last
   (`{stage, pass, scores, receipts}`). A failed gate is reported, never hidden: write `pass: false` with the failing
   check ids.

## Merge, check, promote

- `world_wait {until: {branches: {group: "short", state: settled, need: all}}, wait_s: 180}`; send it again while
  `met` is false. Then, in `merge_order`, for each member whose `verdict.json` passes:
  `world_merge {world_id: <trunk>, theirs: {world: <branch>}}`.
- The typed files merge by unit (`world.types.json`):
  - the timeline by clip;
  - the panels by panel id;
  - one cue a file;
  - a MIDI region by note id.
  A `conflicted` answer goes to `render-box-merge`; never pick a side without reading both.
- After every merge, run `world_perf_check {world_id: <trunk>, timeline: "perf/short/timeline.json"}`. A `SRC_MISSING`
  for a stage not merged yet is expected; any other failure stops the merges. A `DERIVED_STALE` means a take changed
  after its face was made: run the face stage again.
- **The closing comparison** (`compare` in the plan): render the clay keys again on the trunk head, with the same op,
  params and machine class, and save them beside the branch's. Then run `world_render_diff {version: <previs branch
  head>, to_version: <trunk head>, frames, expect: "same"}`. It passes only when no merge after previs changed what
  the picture is made from. A difference means a stage wrote a scene input it does not own: find it from `world_diff`.
- `world_promote` the trunk's result where the person wants it, `world_group_close {winner}`, and `world_tag` the
  promoted version with the checks that passed.

## The motion and mix stages

- **motion** runs once `cast` has landed: `motion.match` on each figure's path, then `motion.retarget` onto its
  figure, saving the body layer under `perf/<who>/body/`. The retargeted root carries the travel and the heading, so
  each previs figure has one mark with no turn (`facing_deg: -90`); never key marks on top of a body layer. Gate on
  the match report's point misses and seams and the retarget report's skate and limb errors.
- **mix** runs once voice, sound and previs have landed: `mix.build` over the take, the rain, the bus and the
  pad, then one `ffmpeg.run` laying the mix under the silent picture. Change the balance in the template's mix
  text, never by hand on a stem. A failed loudness, peak or masking check is the mix's failure: report it.

## Numbers that hold

| Check | Where | Limit |
| --- | --- | --- |
| A line heard back | `audio.direct` metrics | word error and onset blockers as `audio.line_check` |
| Turns on the clock | `audio.dialogue_time` metrics | each turn's speech within a frame of plan |
| Face track | kit face-layers report | ARKit names, keys in range, `derived_current` |
| Timeline sync | `world_perf_check` | clips in sync within 1 frame, voice clips equal to their WAVs within 1 frame |
| Previs | `previs.render` metrics | P01 to P14 (lens, framing, line, eyelines, exposure, blur) |
| Board | `board.from_previs` metrics | every board check, the animatic passing `perf.check` |
| Sound | `sound.cues`, `music.midi`, `sound.measure` | no cue problems, no region problems, true peak at most -1 dBTP |
| Mix | `mix.build` metrics | -27 LUFS within 2 LU, true peak at most -2 dBTP, stems null, dialogue band index at least 0.7 |
| Picture held | `world_render_diff` | `expect: same` on the clay keys |

## Habits

- One coordinator writes the trunk; members write only their branches. Shared files always take `if_version`.
- A member that cannot pass its gate stops and reports; it never edits another branch's paths or the plan.
- Write measured times back into `plan.json`'s estimates after a run, so the next price is a measurement.
