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

One film has been made from it, on 9 Dec 2026, on the hosted Render Box: every stage ran and `mix/short.mp4`
exists, but the picture fails its own checks. [First film, 9 Dec 2026](#first-film-9-dec-2026) gives the measured
times, the spend and what went wrong.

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
| previs | 2,150 s (1,116 s of it the lit frames, at the measured 3.9 s a frame on a 16 vCPU CPU machine; the clay call at the op's own estimate, 985 s) |
| board | 48 s |
| sound | 279 s |
| mix | 95 s |
| the closing render diff | 1,034 s |
| **All stages** | **4,717 s, 78.6 machine-minutes** |

These are machine-seconds on 16 vCPU machines. The lit frames' figure is measured (each stage's own measured
times are in `plan.json` under `measured`); the other calls are priced from their ops' estimates. `previs.render`'s
is film 3's measured lit call of four 60-frame shots (985 s), so it overstates the clay call and its re-render in
the closing diff, which render three key frames grey.
`audio.direct` and `face.from_audio` take a GPU machine when one is free. Wall time is much shorter, because calls
of one stage run side by side and a warm machine skips most of its 45 s start. The lit frames dominate the total;
on a G4 they should be several times faster, still unmeasured. Ask `render_quote` for the real figure before a
run.

## First film, 9 Dec 2026

The first film ran on the hosted Render Box in its default storage, from 05:00 to 05:45 UTC on 10 Dec (9 Dec in
San Francisco). The world is `w_8653368ec51cebb748b3`, tagged `first-film-20261209` at version 9 with the eight
stage verdicts merged under `verdicts/`. The film is `renders/run_fc4bf902ade2775b733d8a63/out/short.mp4`: AV1
960x540, 240 frames at 24 fps, with 10.0 s of AAC audio.

| Stage | Machine-seconds | Wall time | Machines | Estimated USD | Gate |
| --- | --- | --- | --- | --- | --- |
| cast | 111.6 | 1.3 min | CPU | 0.0040 | pass |
| voice | 217.5 | 4.6 min | `audio.direct` on an L4, 103.9 GPU-s; the rest CPU | 0.0208 | fail |
| sound | 249.1 | 2.4 min | CPU | 0.0037 | fail |
| face | 253.0 | 20.7 min | `face.from_audio` on an L4, 46.2 GPU-s, after 13.6 min waiting for one; kit calls CPU | 0.0167 | pass |
| motion | 112.6 | 2.2 min | CPU | 0.0038 | pass |
| previs | 1,239.3 | 16.0 min | CPU; the lit frames took 5.4 min of wall time on four machines | 0.1132 | fail |
| board | 47.7 | 2.9 min | CPU | 0.0006 | pass |
| mix | 94.3 | 2.4 min in two calls | CPU | 0.0015 | fail |
| the closing render diff | 81.3 | 1.7 min | CPU | 0.0043 | pass |
| **All** | **2,406.4 (40.1 min)** | **44.6 min** | | **0.1686** | |

CPU means a t2d-standard-16 spot machine and the L4 a g2-standard-16. The run charged 0 credits, and the USD
column is the engine's own estimate. Failed and repeated calls used about 132 more machine-seconds (two face-layers
calls and one unpacking call) and $0.0011. The stages ran side by side, so the wall times add up to more than the
run's 44.6 min.

The film is not cinematic yet. The set and the light read as a bus shelter at night. Little else works:

1. **A black box hides both people.** Each figure's `.blend` from `human.build` still has a 2 m cube at the
   origin (every subject's lowest point in `dump.json` is at -1.0 m). It renders as a black block over Ada and
   Ben in the wide shot and fills the bottom of both close-ups. The same cube breaks previs's framing and floor
   checks (P02, P03 and P09).
2. **The close-ups miss the faces.** S02 and S03 show only the top of a head at the bottom edge of the frame.
   Both figures are keyed at the origin. The axis and eyeline checks fail in every shot (P05, P06).
3. **The dialogue cannot be heard over the rest.** The mix fails `dialogue_band_index` at 0.31 (it needs 0.7 to 1),
   because the rain and the bus mask the lines. The takes also miss their slots: `audio.direct` failed slot and
   onset, and `audio.dialogue_time` failed the gap between the lines (1.6 s against a 1.3 s band).

What the failures mean, and what the run changed:

- **The face-layers calls needed each take's face as an input.** The timeline's lip-sync clips name
  `face/takes/L0x.face.json` in `derived_from`. Without that file the kit stops with `derived_current`, "lipsync:
  its source is missing". The run added it to each call; the template's calls still omit it.
- **Ben's line starts at frame 170, not 172.** The timed take starts at 170 and the speech at 172.
  `face_derive.ben.json` says 172; the run used 170.
- **`sound.measure` measures the bus cue against `pad.wav`,** so its verdict fails for the wrong reason.
- **The picture call is fine as written.** The first send of its 240 inputs was cut in transport (`ECONNRESET`)
  and created no job; the same call sent again ran in 48.3 s. Splitting it by glob is refused: `-pattern_type`
  is not on `ffmpeg.run`'s allowlist (`OP_NOT_ALLOWED`).
- **`world_perf_check` could not measure the timeline** (`SRC_MISSING` on 12 of 13 schema checks). Every call
  wrote its outputs to `renders/`, and none was copied into its branch at the `save` path the plan gives, so the
  world held the plan's text but not the takes, curves or cues. A run that should pass this gate must write those
  files into the branch.
- **The closing render diff passed.** The clay keys rendered again from the same inputs matched the first render
  (SSIM 1.0, PSNR 99 dB, no changed pixel).
- **An L4 can take a long time to come free.** `face.from_audio` waited 815.5 s for one
  (`RENDER_MACHINES_BUSY`) and then ran in 54.9 s.

### Fixed at the source after the first film (10 Dec 2026)

Each fault was fixed where it starts; the next film checks them with the same plan.

- **The box was Blender's startup cube.** `human.build` saved the factory scene's 2 m cube with every figure, and
  `previs.render` draws every object in a figure's file. `human.build` now clears the startup scene and stops
  `SCENE_STRAY_OBJECT` when anything but the figure is left. `previs.render` refuses an older figure file that still
  holds objects outside its rig (`FIGURE_INVALID`).
- **The figures stood bowed.** `motion.match` gave both holds CMU 140_07, an "Idle" that leans about 30 degrees
  forward for all but its first second. On the figures the lean grew to about 60 degrees, so their heads sat about
  0.45 m low and leaned toward each other. The library now records each clip's lean, and a hold that asks for no
  bend pays for any lean past 12 degrees.
- **The close-ups aimed at fixed points.** The camera can now `aim_on` a figure, which turns it each frame to put
  the eyes, as the rig holds them, at `aim_at` in the frame. S02 and S03 use it, from about 1.45 m, for a real MCU.
  The wide shot moved in to 4 m.
- **The eyeline check read the figure's root, not its body.** Motion turns the body inside its root, so a rigged
  figure now faces square to its hips as posed.
- **The shots named the wrong side of the line.** Every camera stands on side B of SC1's line of action, so the
  shots now say B.
- **The mix masked the lines.** The rain is now at -14 dB and the pad at -10 dB, and the duck goes 20 dB deep and also
  covers the bus. Measured again on the first film's own takes, `dialogue_band_index` is 0.80 (it was 0.31; it
  needs 0.7), with the loudness still at -27 LUFS.
- **The template's own faults:** the face-layers calls now send the take's face, Ben's `line_start_frame` is 170,
  and the pad's `sound.measure` names `music_cue: pad`, so it is held only to the cues on the pad's own track.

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
