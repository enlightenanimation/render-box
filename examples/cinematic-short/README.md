# A Cinematic Short, as a Swarm

A 10 s scene (16:9, 240 frames at 24 fps, 960x540) with two people and two lines. Night, a bus shelter, rain on the
roof. Ada asks "Did we miss the last one?"; Ben answers "No. It's late, like us.", and far off a bus comes. Three
shots: a wide two-shot, Ada's single, Ben's reverse.

This folder is a **template**, not a finished film. `world/` is a world's files at version 0, and
[`world/plan.json`](world/plan.json) (`render.short_plan.v1`) is the swarm plan a coordinator runs with the
`render-box-cinematic-short` skill. Each stage is one branch of a
world group, `short.<stage>`. Its calls read the world's files and save their outputs at paths
[`world/owners.json`](world/owners.json) gives that branch. Each stage is gated by its ops' metrics and, where a
timeline is involved, by `world_perf_check`. The coordinator merges the stages in `merge_order` with the typed
merges, and a closing `world_render_diff` checks that no merge after previs changed the picture.

No film has been made from it yet. The first run waits for a CPU image baked with `previs.render` and the motion
library (`motion.match`), and its price is below.

## The stages

| Stage | Branch | What it does | Ops | Needs |
| --- | --- | --- | --- | --- |
| cast | `short.cast` | Ada and Ben as open MPFB2 figures with the game_engine rig and the 52 ARKit keys | `human.build` | - |
| voice | `short.voice` | Both lines performed to their direction, then placed on the scene clock | `audio.direct`, `audio.dialogue_time` | - |
| face | `short.face` | Each line's face, derived to shot frames and stacked with the eyes (blink) layer into one track a character | `face.from_audio`, `sandbox.run` (kit `face-derive`, `face-layers`) | voice |
| motion | `short.motion` | Each figure's body from its path: clips from the open motion library, put on the figure and cleaned up as previs's body layer | `motion.match`, `motion.retarget` | cast |
| previs | `short.previs` | Clay keys scored, then lit Cycles in four calls of 60 frames, then one silent picture | `previs.render`, `ffmpeg.run` | cast, face, motion |
| board | `short.board` | The board and the animatic from the clay frames, lines timed by their takes | `board.from_previs` | previs, voice |
| sound | `short.sound` | Rain and a far bus synthesised as Pd patches, the cue sheet, the pad compiled, rendered and measured | `sound.patch`, `sound.cues`, `music.midi`, `music.render`, `sound.measure` | - |
| mix | `short.mix` | Dialogue, rain, the bus and the pad mixed to the film profile, music and rain ducked under the lines, then laid under the picture | `mix.build`, `ffmpeg.run` | voice, sound, previs |

A run ends at `mix/short.mp4`: the lit picture with the mix under it, beside the board, the animatic and the mix's
stems. The mix text is [`world/sound/short.mix.json`](world/sound/short.mix.json) (`studio.mix.v1`). Each figure in
`previs/scene.json` has one mark with no turn (`facing_deg: -90`) and its body layer from the motion stage, because
the retargeted root carries both the travel and the heading.

## Check it, and price it, without a machine

```bash
python3 examples/cinematic-short/plan.py
```

`plan.py` reads `world/plan.json` and this engine's op table and runs these checks:

- every call of a ready stage names a real op with real params;
- every input exists in the template or is saved by an earlier step;
- every saved path belongs to its stage's branch;
- every pending stage waits for an op that is still missing (today none is pending).

It then prices each call from its op's estimate, or from the call's own estimate where the op's does not fit (a lit
frame). Today's plan:

| Stage | Machine time |
| --- | --- |
| cast | 170 s |
| voice | 181 s |
| face | 514 s |
| motion | 246 s |
| previs | 1,774 s (1,620 s of it the lit frames, at a design 6 s a frame on a 3XL) |
| board | 48 s |
| sound | 279 s |
| mix | 95 s |
| the closing render diff | 154 s |
| **All stages** | **3,461 s, 57.7 machine-minutes** |

These are machine-seconds on 16 vCPU 3XL machines, from design estimates that have not been measured.
`audio.direct` and `face.from_audio` take a GPU machine when one is free. Wall time is much shorter, because calls
of one stage run side by side and a warm machine skips most of its 45 s start. The lit frames dominate the total;
on a G4 they should be several times faster, also unmeasured. Ask `render_quote` for the real figure before
the first run, and write the measured times back into `plan.json`'s estimates afterwards.

## What it teaches

- **One branch per stage, one owner per path.** `owners.json` gives each stage's outputs to its own branch. Shared
  files take an `if_version`: the timeline, the previs scene, the panels and the plan. Two stages never write the
  same path, so their merges cannot conflict on files.
- **Typed merges on the shared files.** `world.types.json` types the timeline (merged by clip), the panels (by panel
  id), the cue files (one cue a file) and the MIDI region (by note id). The voice stage retimes the line clips while
  the face stage sets the lip-sync clips' `derived_from`; the two edits touch different units of one file and merge
  without a conflict.
- **A derived layer knows its source.** Each lip-sync clip names the take it was made from, by sha256. A new take
  turns the layer stale in `world_perf_check` (`DERIVED_STALE`) instead of playing an old mouth.
- **The same clock everywhere.** The face tracks, the voice clips, the cues, the board's animatic and the previs
  frames all count 24 fps frames from 0, so `world_perf_check` can check the sync without a render.

## What is in the folder

```
plan.py                       the plan's rules and its price (standard library only)
world/plan.json               the stages, their calls, saves, gates and merge order
world/owners.json             which branch owns which paths; the shared ones
world/world.types.json        how the shared text files merge
world/cast/*.cast.json        human.build's two figures
world/voice/direction.json    audio.direct's two lines, with their direction curves
world/voice/turns.json        audio.dialogue_time's two turns on the scene clock
world/face/*.emotion.json     face.from_audio's mood keys for each character
world/face_derive.*.json      kit face-derive specs (at the world's root: the kit reads paths next to its spec)
world/face_layers.*.json      kit face-layers specs, reading each character's face lanes from the timeline
world/perf/*/face/eyes.curves.jsonl   hand-keyed blinks, kept out of the lines
world/perf/short/timeline.json        the shot's clock: camera, voice, face and cue lanes
world/previs/scene.json       the set, the figures with their face tracks, the lights and three shots in lens terms
world/board/panels.json       three panels, keyed by id
world/motion/*.path.json      motion.match's paths: where each figure stands, steps and faces
world/sound/*.pd, sound/cues/*.cue.json, music/   the rain and bus patches, the cue sheet, the tempo and the pad
world/sound/short.mix.json    mix.build's mix text: lanes, ducking, the room and the film profile
```
