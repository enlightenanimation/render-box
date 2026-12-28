# Release notes

## v0.2.8 (December 2026)

Render Box can now simulate more of the physical world, then film it. There are 18 new operations, all on CPU.

- **Collapse.** `structure.collapse` loads a structure until its joints break and it comes down. `volume.vdb` turns any solver's smoke or dust into a volume that Blender can render.
- **Liquids and soft food.** `fluid.sph` pours, fills and spills a liquid and accounts for its millilitres. `softbody.mpm` presses, cuts, squeezes and pours dough, soft food and grains.
- **Kitchens and robots.** `physics.compose` has kitchen fixtures and tableware. `robot.place` finds where an arm can reach its work, `robot.move` does the job on the robot's own motors, and `task.check` says whether the job is done. `contact.drake` measures a grip over an area of contact.
- **Structures and stress.** `structure.frame` names the first member of a frame to fail. `mesh.from_cad`, `fea.solve` and `fea.view` take a STEP part to its stress, vibration or buckling, and draw it.
- **People.** `motion.layer` puts a wave on a walk, `motion.gesture` times gestures to speech, `face.expression` writes expressions as curves, and `measure.gesture` reads a gesture back. `audio.speak.cpu` speaks English in a preset voice. `human.build` gives a person better skin, eyes and hair. `video.character_reference` prepares reference pictures from your own head turn, and asks for your consent.
- **Friction.** `physics.fit` also finds twisting and rolling friction.

**Fixed**

- A script on a Blender that stays open now has the same `out/` folder and the same arguments as in a one-time render. Before, the files it wrote to `out/` were lost, and the tutorial films stopped before they were joined.
- A Blender that closed by itself between two calls is no longer reported as lost (`STATE_LOST`).
- The arm64 image recipe leaves out PoseLib, which has no arm64 package. There, `image.camera_pose` refuses with `NOT_IN_IMAGE`.
- `media.fetch` trusts the same certificates as the machine it runs on.
- `/health` and `ops_list` say which version of the engine is running.

### Shared machines and log repairs

- **Shared machines (multi-job berths, off by default).** When turned on for explicit workspaces (`"only": ["*"]` is required to include every workspace), several jobs from the same tenant and workspace share one large machine in isolated berths (separate files, processes, memory, and no outbound network for caller code). Running machines fill first, empty machines close, an out-of-memory call beside neighbours retries once alone, neighbour-induced cut-shorts are marked (`meters.cut_short`), silent shared machines are probed concurrently so one unresponsive host never blocks everyone's start, and refused deletes are retried with a bounded cap.
- **Six log-driven sizing, cancel, and lease repairs.**
  1. Edited scripts reuse recent run history instead of resetting to a cold small-machine estimate.
  2. Unseen scripts are sized from the caller's allowed wall time so long runs start on a large machine.
  3. A call ended by its wall limit escalates to a larger machine on its next run.
  4. The series key includes extra input filenames so unrelated scripts sharing a generic entrypoint (such as `run.sh` or `go.sh`) do not skew one another's runtime or core estimates.
  5. Cancelled calls settle within ten minutes (including when the run already ended on its own), and a stuck batch's machines are not handed to the next call.
  6. A lease renewal whose response was lost or written before a later error stays with its holder, and two processes never share an epoch.

### Policy export contract and cloth areal mass

- **`rl.train` → `policy.export` ONNX contract.** `rl.train` now exports contiguous `[in, out]` weight matrices (`W0`, `W1`, …) for both PPO and SAC, matching `policy.train`, `policy_file`, `env.rollout`, and `policy.export`.
- **Constant-column std floor.** `policy_rl.Norm.std` floors constant or near-constant observation columns (`s <= 1e-4 * (1 + |mean|)`) and `n <= 1` to `1.0`, avoiding `1e-6` blow-up so float32 ONNX exports pass strict `tolerance=1e-4` parity checks under `onnxruntime`.
- **`act_offset` parity.** Optional `act_offset` (default zero, validated as `action_size` finite numbers) is honoured consistently by `policy.export`, `policy_file`, `env.rollout`, and `physics.batch_policy`. `policy.export` records `output.offset` in `export.json`, checks `within_scale` around `act_offset`, and omits the trailing ONNX `Add` node when all entries are zero.
- **`cloth.drape` areal mass.** Presets store areal density in kg/m² (`silk` 0.15, `cotton` 0.3, `denim` 1.0, `leather` 0.4, `rubber` 3.0, `hair` 0.05, `paper` 0.2, `card` 0.4). For unmade garments, `cloth.drape` computes world-space `mesh_area_m2` to scale per-vertex `mass` (`(areal_density * area_m2) / vertices`, clamped to `[1e-5, 10.0]`) and `air_damping` (`150.0 * area_m2 / vertices`, clamped to `[0.0, 10.0]`), reporting `area_m2`, `vertex_mass_kg`, and `total_mass_kg`. Procedural `make: "skirt"` and `make: "top"` overrides keep their preset mass unchanged.

### What each new operation needs

`render ops list` says what your own machine can run now. `audio.speak.cpu` and `contact.drake` are listed on every
machine, and refuse with `NOT_IN_IMAGE` where their tools are missing.

| Operation | Without Docker | In the full Docker image |
| --- | --- | --- |
| `motion.layer`, `motion.gesture`, `face.expression`, `measure.gesture`, `fea.view` | NumPy | Yes |
| `task.check`, `robot.place`, `robot.move`, `structure.collapse` | MuJoCo in the graphics Python | Yes |
| `softbody.mpm` | Not available | Yes |
| `structure.frame` | PyNite in the graphics Python | Yes |
| `fea.solve` | Your own CalculiX (Linux) | Yes |
| `mesh.from_cad` | Your own Gmsh | On amd64 only |
| `volume.vdb` | Blender | With Blender, which it fetches on first use |
| `video.character_reference` | Setup fetches most parts | Yes |
| `audio.speak.cpu` | Not available | Yes |
| `fluid.sph` | SPlisHSPlasH in the graphics Python, where PyPI has a wheel | On amd64 only |
| `contact.drake` | Drake installed in the graphics Python | Not included |

Not yet verified: the full Docker image has not been built from this version, on amd64 or on arm64. An image you built from an earlier version lacks the new tools, so build it again.

## v0.2.7 (2026-12-19)

- **Official MCP Registry listing**: Render Box is listed as `app.superdirector/render-box`. `server.json` at the repository root describes the PyPI package `render-box-engine` and its local MCP endpoint `http://127.0.0.1:<RENDER_PORT>/render/mcp`. No engine change.

## v0.2.6 (2026-12-18)

- **Wave 3 Permissive OSS Toolpack (CPU + GPU + Blender)**: added SHA-256-pinned `bonedry` (MIT Rust headless rigging/kinematics), `hypbr` (MIT 500-material seamless PBR synthesizer), `partfit` (Apache-2.0 multi-part 3D assembly), `walzerjs` (MIT programmatic JS/WASM audio scoring), `ply2d` (MIT 2.5D pixel-art sprite-stacking), `lumenshaders` (MIT WebGL2 shader studio), `handcraft` (MIT 64 60fps hand animations + `worker/blender_handcraft.py` in `render-box-blender`), `reverse-animate-anything` (MIT universal 3D animation retargeting), and GPU `kinesia` (CC0-1.0 multi-person monocular 3D mocap).
- **Hosted Knowledge Index Expansion (SuperDirector MCP `/mcp/knowledge`)**: expanded from 178 to 188 curated skills (+10 net-new skills covering reverse video deconstruction, ComfyUI agent pipelines, 6-master film scoring, anti-AI-slop design gates, explainer channel styles, transcript cutting, UI motion transitions, viral topic research, geospatial storytelling, and game-engine agent rendering; +6 upgraded frontier/short-drama/camera/Three.js/rigging/materials skills) and re-embedded the private `v026` ML retrieval stack while keeping the public OSS package ultra-lean (4 core skills, 0 private leaks).

What changed in each release, newest first; where nothing has checked a claim, it says "not yet verified".

<img src="media/the-last-train.webp" width="640" alt="The train doors open, the rat jumps the gap, and inside it sits on the carriage floor">

The Last Train as it is now, remade after release candidate 4; notes about its earlier version say so.

<!-- operations: build_index.py writes this section from the op rows (ops.py); never edit it by hand -->
## The operations today

Render Box lists 314 operations, and 312 of them run on a proven image. The other 2 wait for an image that carries them: `audio.voice_clone`, `video.portrait_speak`.

| Family | Operations |
| --- | --- |
| `assembly` | `assembly.mjcf` |
| `audio` | `audio.adr`, `audio.align`, `audio.clean`, `audio.dialogue_time`, `audio.direct`, `audio.fx`, `audio.isolate_voice`, `audio.line_check`, `audio.loudness`, `audio.master_match`, `audio.measure`, `audio.process`, `audio.restore`, `audio.separate`, `audio.speak`, `audio.speak.cpu`, `audio.speaker_match`, `audio.stretch`, `audio.transcribe`, `audio.voice_clone` (waits for an image), `audio.voice_consistency`, `audio.voice_convert`, `audio.watermark` |
| `blender` | `blender.check`, `blender.lineart_svg`, `blender.preview`, `blender.render`, `blender.rigid_drop` |
| `board` | `board.from_previs` |
| `cad` | `cad.build`, `cad.drawing` |
| `chem` | `chem.batch`, `chem.measure`, `chem.run` |
| `cloth` | `cloth.drape`, `cloth.sim` |
| `color` | `color.film_lut`, `color.ocio_lut` |
| `comic` | `comic.balloons` |
| `contact` | `contact.drake` |
| `crowd` | `crowd.flow`, `crowd.run` |
| `d2` | `d2.render` |
| `data` | `data.read` |
| `dataset` | `dataset.labels`, `dataset.read`, `dataset.render` |
| `demo` | `demo.generate` |
| `edit` | `edit.export` |
| `env` | `env.rollout` |
| `export` | `export.fmu`, `export.ros2` |
| `face` | `face.expression`, `face.from_audio`, `face.head_fit`, `face.readback`, `face.shapes_from_template`, `face.visemes` |
| `fea` | `fea.solve`, `fea.view` |
| `fem` | `fem.solve` |
| `ffmpeg` | `ffmpeg.run` |
| `filter` | `filter.state` |
| `fit` | `fit.actuator` |
| `flow` | `flow.lbm` |
| `fluid` | `fluid.sph` |
| `fmu` | `fmu.run` |
| `foley` | `foley.events` |
| `font` | `font.bitmap`, `font.msdf` |
| `fracture` | `fracture.crack` |
| `glsl` | `glsl.render` |
| `graphviz` | `graphviz.render` |
| `hair` | `hair.batch` |
| `heat` | `heat.grid` |
| `human` | `human.build` |
| `ik` | `ik.coupled` |
| `image` | `image.anime_fx`, `image.boil`, `image.calibrate`, `image.camera_move`, `image.camera_pose`, `image.cel_ink`, `image.convert`, `image.cutout`, `image.datamosh`, `image.depth_layers`, `image.detect`, `image.die_cut`, `image.dither`, `image.edit`, `image.film_look`, `image.geometry`, `image.hatch`, `image.ink_flow`, `image.inpaint`, `image.lift_to_splat`, `image.match`, `image.mypaint`, `image.paint`, `image.palette_lock`, `image.palette_lut`, `image.perspective`, `image.pixel_clean`, `image.png_shrink`, `image.print_export`, `image.print_sheet`, `image.qrcode`, `image.remove_background`, `image.segment`, `image.shadow_threshold`, `image.sheet`, `image.streamlines`, `image.tonemap`, `image.torn_edge`, `image.watercolour`, `image.watermark`, `image.watermark_read` |
| `interactive` | `interactive.bots`, `interactive.play` |
| `kit` | `kit.isometric` |
| `labels` | `labels.points` |
| `line` | `line.flow` |
| `liquid` | `liquid.surface` |
| `log` | `log.read`, `log.write` |
| `lottie` | `lottie.render` |
| `manim` | `manim.render` |
| `material` | `material.synth` |
| `matte` | `matte.render` |
| `measure` | `measure.audio_match`, `measure.chart_truth`, `measure.clearance`, `measure.convergence`, `measure.cuts`, `measure.dynamics`, `measure.gesture`, `measure.grade`, `measure.grain`, `measure.layout`, `measure.mechanism`, `measure.mesh_match`, `measure.motion`, `measure.odometry`, `measure.playtest`, `measure.printability`, `measure.remake`, `measure.replay`, `measure.slides`, `measure.text_match`, `measure.tokens`, `measure.trace`, `measure.trajectory`, `measure.visual`, `measure.xray` |
| `media` | `media.concat`, `media.credentials`, `media.evidence`, `media.fetch`, `media.join`, `media.probe`, `media.transcode`, `media.verify` |
| `mermaid` | `mermaid.render` |
| `mesh` | `mesh.collision`, `mesh.collision_set`, `mesh.explode`, `mesh.flex`, `mesh.fracture`, `mesh.from_cad`, `mesh.from_depth`, `mesh.skin_transfer`, `mesh.volume` |
| `mix` | `mix.build` |
| `mjcf` | `mjcf.conveyor` |
| `model` | `model.bake`, `model.preview`, `model.sprite_sheet` |
| `motion` | `motion.gesture`, `motion.layer`, `motion.match`, `motion.retarget`, `motion.spring`, `motion.step` |
| `music` | `music.beats`, `music.midi`, `music.render`, `music.sections` |
| `nav` | `nav.map` |
| `nodes` | `nodes.build` |
| `notebook` | `notebook.grade` |
| `orbit` | `orbit.run`, `orbit.tle`, `orbit.transfer` |
| `particles` | `particles.batch`, `particles.cpu` |
| `physics` | `physics.assemble`, `physics.batch`, `physics.compose`, `physics.control`, `physics.fit`, `physics.keys`, `physics.measure`, `physics.optimize`, `physics.run` |
| `plan` | `plan.motion` |
| `points` | `points.grid` |
| `policy` | `policy.chunks`, `policy.export`, `policy.train` |
| `previs` | `previs.render` |
| `procgen` | `procgen.blocks`, `procgen.room`, `procgen.terrain` |
| `puppet` | `puppet.export`, `puppet.from_layers`, `puppet.render` |
| `real2sim` | `real2sim.fit_light`, `real2sim.fit_pose`, `real2sim.mjcf`, `real2sim.reconstruct` |
| `report` | `report.build` |
| `rig` | `rig.auto`, `rig.build`, `rig.spring` |
| `rl` | `rl.train` |
| `robot` | `robot.check`, `robot.convert`, `robot.fetch`, `robot.move`, `robot.place`, `robot.pose`, `robot.walk` |
| `sandbox` | `sandbox.run` |
| `score` | `score.from_cuts` |
| `sensor` | `sensor.simulate` |
| `slides` | `slides.marp`, `slides.write` |
| `softbody` | `softbody.mpm` |
| `sound` | `sound.cues`, `sound.design`, `sound.measure`, `sound.patch`, `sound.resample`, `sound.spatial` |
| `splat` | `splat.animate`, `splat.camera_path`, `splat.proxy`, `splat.train` |
| `sprite` | `sprite.flipbook`, `sprite.pack`, `sprite.slices`, `sprite.tilemap` |
| `story` | `story.compile` |
| `structure` | `structure.collapse`, `structure.frame` |
| `svg` | `svg.morph`, `svg.render`, `svg.simplify`, `svg.strokes`, `svg.trace` |
| `tactile` | `tactile.patch` |
| `task` | `task.check` |
| `terminal` | `terminal.record` |
| `terrain` | `terrain.track` |
| `thermal` | `thermal.register` |
| `tokens` | `tokens.build` |
| `track` | `track.ground` |
| `typst` | `typst.compile` |
| `vehicle` | `vehicle.run` |
| `video` | `video.alpha`, `video.camera_solve`, `video.character_reference`, `video.corner_pin`, `video.depth`, `video.face_match`, `video.face_replace`, `video.face_restore`, `video.face_swap`, `video.flow_raft`, `video.frames`, `video.gif`, `video.grade`, `video.grade_match`, `video.hand_check`, `video.hand_repair`, `video.inpaint`, `video.interpolate`, `video.lip_sync`, `video.lip_sync.sharp`, `video.matte_refine`, `video.mocap`, `video.people_track`, `video.planar_track`, `video.point_track`, `video.portrait_animate`, `video.portrait_speak` (waits for an image), `video.pose_track`, `video.reframe`, `video.relight`, `video.remove_background`, `video.segment`, `video.stabilize`, `video.steady_style`, `video.tag_poses`, `video.transition`, `video.upscale` |
| `volume` | `volume.vdb` |
| `waves` | `waves.solve` |
| `web` | `web.capture`, `web.capture.gpu`, `web.pdf`, `web.snapshot` |
<!-- /operations -->

<!-- v0.2: docs/index/draw_grids.py writes this section from the grid files and the index; never edit it by hand -->
## v0.2, December 2026

The second release. An agent can search what Render Box knows by keywords at any step, read a card for each tool, and follow a written procedure inside a versioned world.

- **A keyword index.** Skills, guides and worked examples are searched by keywords, like a search index made for a language model. Pages and queries are in English in this release.
- **A card for every tool.** What it does, its keywords, know-how, pros and cons, and how it compares with the alternatives; items drawn from public pages name their source.
- **Procedures in a versioned world.** A page for each of 52 styles, and procedures for kinds of film, simulation methods and creative methods, give the steps in order inside a world: create, branch, change, compare, and merge branches by instruction (efforts, terrain pieces, animation segments). A written guide covers each of 51 project types.
- **Robotics and physical simulation.** 29 task types across 26 physical systems. A task can be packaged as a benchmark environment with a hidden verifier, and 176 worked packages show the form.
- **Coverage check.** 2,511 of the 2,652 project-and-style pairs and 644 of the 754 task-and-system pairs have a written route; the README draws them.
- **Operations.** 314 operations are listed and 312 of them run on a proven image today; 355 skills teach them. The table above names each one.
<!-- /v0.2 -->

### Known limits of v0.2

Measured on 15 December 2026 unless a line says 14 December.

- **Tool cards.** All 257 older tool cards have their five parts (what the tool does, the words people search by, how
  practitioners use it, pros and cons, and a review against its alternatives), and 83 new cards were added. Every card
  was read again on 15 December: of the review items (documentation, pros and cons, comparisons), 85.8% in set a,
  77.1% in set b, 89.2% in set c and 79.5% in the newest set are tied to a page that says them; the rest are our own
  judgement. The card's own description of its operation is not counted.
- **Fact search.** Measured on 15 December on the wave-2 tree: the right fact comes first for 80.0% of 200 held-out
  fact questions and within the first three for 93.5%; the aim is 85% first.
- **Hosted briefs.** Measured on 15 December on the wave-2 tree: on 30 held-out briefs for the hosted service, the
  index puts the right chain of steps first for 20.
- **Finding a tool card.** Measured on 15 December on the wave-2 tree: searched by one of its own keywords, a tool's
  card comes first for 68.7% of 1,226 held-out keywords and within the first three for 81.2%.
- **Routing unseen briefs.** On 14 December an agent working from the index alone routed 25 of 40 unseen briefs
  through the whole ordered pipeline, and 10 of 40 on a harder set. The routing fixes made since have not been
  measured on this release's tree.
- **Questions in other languages.** v0.2 answers questions in English only. A keyword lexicon for 14 other languages
  is left out until its binary file has been reviewed for publication; with it, no language came within 0.05 of
  English.
- **Proofs.** All 13 kinds of work were proven by a fresh run in the cloud for this release.
- **Open image.** It carries no H.264 or HEVC encoder, so its ImageMagick reads and writes no HEIC and its ntsc-rs
  reads no H.264 input (GStreamer's FFmpeg plugin is left out); the hosted image has both.
- **Next image round.** `audio.voice_convert.chatterbox`, and the Blender split and engine fixes made after these
  images were baked, come with the next image round.

## Rigs, face shapes, mouth shapes and cloth, 13 December 2026

Four operations, none run on a hosted machine yet (not yet verified). `rig.auto` fits a Rigify template to a model's
height, generates the rig and binds it. `face.shapes_from_template` carries a donor head's shape keys onto another
head by nearest point. `face.visemes` turns a transcript's timed words into nine mouth shapes from spelling, with no
audio model. `cloth.drape` runs Blender's cloth solver on one object and measures stretch and settling.

## Look helpers in the Blender skill, 13 December 2026

`skills/render-box-blender/looks.py` gives a script cel shading for Cycles and for EEVEE, an inverted-hull outline
for each engine, camera-space vertex snapping for the PS1 look, and a line boil. The skill says which engine each
route needs. The names were checked against the Blender 5.3 source; no helper has been rendered (not yet verified).

## Blender extensions a call may name, 13 December 2026

`blender.render` and `blender.preview` take `extensions`: up to 8 ids from a pinned set of twelve GPL add-ons
(stepped animation, stop-motion curves, terrain, rooms, toon conversion for Cycles, Freestyle SVG, material baking,
vector baking, hatching, quad retopology, MagicaVoxel import, clouds). Each is enabled before the call's script.

- The image recipe fetches each archive by size and SHA-256, unpacks it, and stops the bake unless every one
  registers in background Blender with the operators the set names. No image has been made with the set yet, so until
  one is, a call that names an extension fails `BLENDER_EXTENSION_UNAVAILABLE`. Not yet verified on any machine.
- An id outside the set is refused before any machine starts.

## EEVEE on GPU machines, 13 December 2026

`blender.render` and `blender.preview` take `engine`: `CYCLES` (the default) or `BLENDER_EEVEE`. A session call may
set it too. Not yet verified: no EEVEE frame has been rendered on a hosted machine.

- An EEVEE call runs on a GPU machine only. It waits for one, never takes a CPU machine, and never reuses a warm
  scene or a machine another call left. An engine that offers no GPU machine refuses it at once with
  `BLENDER_ENGINE_NEEDS_GPU`; a self-hosted engine offers none today, even on a host with its own GPU.
- A GPU machine whose EEVEE cannot start, or that drew with a software backend, fails the call with
  `EEVEE_UNAVAILABLE`. A Cycles frame never takes its place.
- `denoise`, `passes` and `splats` belong to Cycles and are refused by name with EEVEE.
- The receipt keeps `params.engine`. Workbench stays unoffered.

## Worlds that branch, and 47 new operations, 8 December 2026

Render Box goes from 46 operations to 93, and from 31 tools an agent receives to 44. Most of the new operations
write a scored `out/metrics.json`, so an agent can check its own work against a number instead of a guess. Almost
none of them has been run on a live engine yet; each section says what has.

**Ops that wait for an image.** A new operation needs an image that carries its program, model or assets. Until such
an image is running, `ops_list` shows the operation `available: false` with the reason (on the hosted Render Box,
"it comes with the next image bake"), and a call is refused before any machine starts. On the open Docker image,
the operations that need the hosted service's GPU set (`face.from_audio`, `audio.direct`, `measure.text_match`,
`physics.batch`, `chem.batch`, `particles.batch`, `hair.batch`) stay unavailable, and so do the ones whose parts it
does not carry yet; `ops_list` names what each one lacks.

- **Worlds that branch and merge.** `world_branch` makes a named branch without copying a byte, `world_diff` compares
  two versions in milliseconds (curves, cues, panels, timelines and MIDI regions by their units, not their bytes),
  `world_merge` merges file by file against the nearest common version, and leaves a conflict as a file to resolve,
  never a silent pick, and `world_promote` lands a finished branch. `world_tag` names a version for good. For many
  agents at once, `world_group_open` gives each member its own branch, budget and admission rate, and `world_wait`
  holds one request until a set of branches settles, so a coordinator does not poll. `world_compare` ranks up to 64
  versions by their saved measure reports against a rubric, `world_render_diff` compares two versions' renders, and
  `world_perf_check` checks a performance timeline (face, body, voice, cue and camera lanes) from storage. The
  [merge skill](../skills/render-box-merge/SKILL.md) says how to work in branches.
- **Measures.** `measure.replay`, `measure.motion`, `measure.cuts`, `measure.layout`, `measure.visual` (a render
  against a reference, with a noise floor and the objects that changed), `measure.text_match` (how well a picture
  matches a text prompt), `measure.trajectory` and `measure.trace` (a run's object log against a golden program's).
  Every call now carries a run record of what it ran, which the result returns.
- **Faces, voices and dialogue.** `face.from_audio` turns a spoken line into the 52 ARKit face curves (NVIDIA
  Audio2Face-3D, hosted only; measured on a G4). `face.readback` reads a rendered face back and says how far the mouth
  lags the sound. `audio.direct` speaks a directed line, and `audio.line_check`, `audio.dialogue_time`,
  `audio.voice_consistency` and `audio.adr` check and fit it.
- **People and motion.** `human.build` makes an open human figure (MPFB2 and the MakeHuman CC0 assets) that always
  carries the 52 face keys. `motion.retarget` puts motion on a figure and scores its cleanup; `motion.match` walks a
  path through an open motion library (CC0 clips and CMU motion capture). `video.pose_track` captures a filmed person's
  body and face without markers, and `puppet.render` draws a 2D cut-out puppet from the same files.
- **Sound and music.** `sound.cues`, `score.from_cuts` (a score whose hard hits land on the cut's beats),
  `music.midi`, `music.render`, `sound.patch` (Pure Data), `sound.resample`, `sound.measure`, `sound.design`,
  `foley.events` (foley from physics contacts), `mix.build` (delivery mixes) and `sound.spatial` (binaural and
  ambisonics from previs). Surge XT in `music.render` waits for an image that carries it.
- **Physics, molecules and fluids.** `physics.run`, `physics.measure` and `physics.fit` on MuJoCo; `crowd.run`;
  and, on the hosted service's GPU machines only, `physics.batch` (MuJoCo Warp), `hair.batch`, `chem.batch` (OpenMM
  or MACE-MPA-0) and `particles.batch` (Newton's MPM or Warp's SPH), each in rows of many variants at once.
- **Previs, CAD, story.** `previs.render`, `matte.render` and `board.from_previs` turn a blocked scene into clay and
  lit frames and a storyboard. `cad.build` builds a parametric part with build123d on OCCT and judges it against its
  spec, and `model.preview` shows a 3D file (amd64 images only). `story.compile` checks a branching story on every
  path, and `interactive.play` plays it headless (ink, a web build, or Godot where the image passed that case).
  `blender.check` reads a scene's facts, and every Blender session call now reports them.
- **The knowledge graph.** `docs_list` now also lists knowledge-graph nodes (`kind: node`) when asked by kind or by
  words: about 2,500 methods, tools, formats, models, papers, projects and verifiers, with about 2,300 typed links such as
  `requires`, `alternative_to` and `better_than`. Each node is a page in [`docs/graph/`](graph/), and `docs_get` reads
  it like any doc.
- **New skills.** [render-box-cinematic-short](../skills/render-box-cinematic-short/SKILL.md) makes a short film with
  every stage on today's operations, and [render-box-merge](../skills/render-box-merge/SKILL.md) coordinates work in
  branches. There are now 51 skills.
- **The hosted Render Box.** It runs on CPU, L4 and G4 machines with their own images, keeps a pool of warm machines,
  and lets several gateways share one store without one destroying another's work. A line that is fair between
  workspaces gives each call its expected wait.

[What's inside](ml-models.md) names the parts each new operation runs on, and
[the notices](../THIRD_PARTY_NOTICES.md#components-added-on-8-december-2026) list the new tools and their licences.

## Since the first public day, 5 December 2026

If you installed Render Box on 4 December, this is what has changed since.

- **The mice step.** In The Last Train, Weather in a Jar and Chain Reaction, the rat and the mice now set each paw down
  on one spot and lift it again in time with the ground they cover, so their feet no longer slide. The three films
  were rendered again in full at 1920x1080 on the hosted Render Box, and the rat's coat is now street-rat dark.
- **The Last Train's rain and rat.** In the file released on 4 December, the falling rain did not show and the rat had
  no fur. Both are back in the new file.
- **A new film: The Last Train, New York.** An 84 s companion to The Last Train, in an invented New York station at
  1:09 in the morning: three rats and a night porter each want something before the last train goes, and their plots
  cross. It has 24 shots, rendered at 1920x1080 on the hosted Render Box. Its
  [README](../examples/the-last-train-nyc/README.md) lists the calls that made it, and it is on the front page beside
  The Last Train. `the-last-train-nyc.mp4` and `the-last-train-nyc-720.mp4` are in the Tutorial films 2 release.
- **The films to download.** In the [Tutorial films 2](https://github.com/enlightenanimation/render-box/releases/tag/tutorial-films-2)
  release, the six files of those three films (`<film>.mp4` and `<film>-720.mp4`) are replaced. The other eight films
  are unchanged. Their scripts are in render-box-blender, at the commit `render/blender_files.json` pins.
- **Sharper pictures on the front page.** The README opens on a quick cut of all eleven films, about a second of each,
  and its looping pictures are now cut from the 1080p films instead of the 720p copies.
- **How fast it runs.** A new page, [what it runs on, and how fast](gpu-benchmark.md), times the hosted Render Box on
  five kinds of GPU and a CPU machine, with the cost of each job (see the note below).
- **Taking part.** Discussions are open for questions and ideas, issues for faults, and pull requests to `main` for
  changes. [CONTRIBUTING.md](../CONTRIBUTING.md#taking-part) says what a pull request must pass, and
  [SECURITY.md](../SECURITY.md) says how to report a security problem privately. There is a short
  [code of conduct](../CODE_OF_CONDUCT.md).
- **Fixed later on 4 December.** `render setup` fetches Blender from Blender's official mirrors when
  download.blender.org refuses it, each download checked against the pinned SHA-256. A `drawtext` that names no font
  file draws in DejaVu Sans Bold.

## How fast the hosted machines are, 4 December 2026

A new page, [what it runs on, and how fast](gpu-benchmark.md), times the hosted Render Box's operations on the L4 it
uses today, four other NVIDIA GPUs and its CPU machine: three runs each, with seconds, peak memory and cost per job,
and what was not measured. The engine did not change.

## The Blender files move to their own repository, 4 December 2026

Render Box's files that run inside Blender use Blender's Python API, so they are GPL-3.0-or-later. They now live in
[render-box-blender](https://github.com/enlightenanimation/render-box-blender) and this repository holds none of them; it is under the [Apache License 2.0](../LICENSE).
`render setup --only blender` fetches Blender and the engine's scripts together, the image build fetches the scripts,
and `python3 render/blender_files.py examples` puts the films' scene scripts in place, each at the pinned commit and
checked by SHA-256. Without them the engine still starts: the two Blender ops are listed unavailable with that command,
and every other op runs. `blender.preview` now runs the same scene rule as `blender.render`.

## Engine fix, 4 December 2026

A relative `RENDER_DATA` works from rc-37: the engine makes it absolute once, where it reads it. On rc-36 and earlier
the step runner, which starts in each machine's own folder, could not find it, and every call failed `WORKER_LOST`.
Checked on a Mac: the same relative folder failed before the fix and rendered the poster after it.

## Documentation, 4 December 2026

The guide pages now show each main step as a picture of a real run, with about 1,000 words in view and the rest
folded. The engine did not change.

- [Get Render Box running](first-render.md): every block was run as written on a Mac, with four pictures of what it
  printed and made.
- [Connect an AI agent](agents.md): the Claude Code and Codex commands as run, the 31 tools an agent receives, and one
  finished call with its checksum.
- [Run it for yourself or a team](self-hosting.md): the diagram is now a picture, with a second one for a TLS proxy;
  protection and isolation fold away.
- [What's inside](ml-models.md): one before-and-after per model family, made on the hosted Render Box.
- Each page says once that it describes the open engine, and that the hosted Superdirector Cloud Render Box is a
  separate service.

## Documentation, 3 December 2026

The twelve doc pages are now six, each opening with a picture. The engine did not change.

- [Get Render Box running](first-render.md) now also holds the usual snags and what it runs on.
- [Connect an AI agent](agents.md) now also holds the studio kit.
- [Run it for yourself or a team](self-hosting.md) now also holds security and the architecture reference (Under the
  hood), with one simple diagram.
- [What's inside](ml-models.md) now also holds software support.
- [The films](films.md) covers all eleven films, without repeating the front page.

Long tables and measurements fold into collapsed blocks or a Reference heading at the end of a page. The pages went
from 31,934 words to 14,891.

## Release candidate 4, 26 November 2026

This candidate was not public, and its licence was still a draft. Where
something below has been checked, the receipt is named: an install workflow run, a recorded render, or the measured
numbers in [what's inside](ml-models.md). Where nothing has checked it, it says "not yet
verified". What passed on each install route is in [what it runs on](first-render.md#what-it-runs-on).

## What is new

### Wave two of the supporting tools

<details>
<summary>41 more tools for <code>sandbox.run</code> scripts</summary>

The open image gains 41 more tools for scripts run by `sandbox.run`, with no operation of their own
(`RENDER_WAVE2=1`; the hosted image carries their Python group since December 2026): Python audio, speech, vision and OCR tools with their
weights, browser libraries served offline from `/opt/tools/vendor`, Node tools, and command-line programs including
Godot, MLT, ImageMagick, OpenUSD and MVE with texrecon. Every pin is what the 27 November measurement installed on
amd64 and arm64, and each tool has a build check. FFmpeg 9.1, whisper.cpp 1.9.6 and HyperFrames 0.9.102 measured fine
but are held, because the tutorials depend on the versions they would replace. The list, sizes, CPU costs and what was
left out are in [what's inside](ml-models.md#reference-wave-two). An image built with them passed every tool's build check on amd64 and arm64 on 27 November (41 checks each).

</details>

### Mixing filters in `ffmpeg.run`

`ffmpeg.run` and `ffmpeg.nvenc` accept `highpass`, `lowpass`, `equalizer`, `acompressor`, `sidechaincompress`,
`alimiter`, `afir`, `aecho`, `adeclick`, `afftdn` and `agate`. `highpass=f=80` is no longer refused as a file name.
A filter's second input, such as `afir`'s impulse response, must be one of the call's inputs.

### Compressed world downloads

<details>
<summary><code>render world pack</code> and <code>render world fetch</code></summary>

`render world pack` compresses a `world_export` bundle (`.rwb`) into a `.rwb.gz` and writes a manifest with the size
and SHA-256 of both the compressed and the plain file. `render world fetch` takes the `.rwb.gz`, as a path or a link,
checks it against the manifest while it decompresses, never inflating past the expected size, and only then imports it
with `world_import`. Each failure has its own refusal code, such as `DOWNLOAD_HASH_MISMATCH` or `DOWNLOAD_TRUNCATED`.
The same `.rwb` always packs to the same bytes. The engine still imports only the plain `.rwb`.

Observed: a two-version export of The Iris on a hosted engine, 147,456 bytes, packed to 38,945 bytes. A fetch into a
second engine: not yet verified. The [worlds skill](../skills/render-box-worlds/SKILL.md#download-a-world-as-a-file)
describes the format.

</details>

### Three identity operations

`video.face_replace`, `audio.voice_convert` and `audio.clean`, each measured once on a hosted CPU machine.

<details>
<summary>What was measured, and what changed after</summary>

- `video.face_replace` replaces a face in one shot with a donor face. Measured once on a hosted 16 vCPU CPU machine:
  4.92 s per input second on 8.0 s of a 1920x1080 two-shot (192 frames), 5.02 s with an occluder, 3.25 s for a
  composite-only rerun, peak memory at most 4,363 MiB (about 4.3 GiB). Every pixel outside the matte was unchanged
  (largest difference 0, and 0 again after a lossless FFV1 encode), and there were 0 identity switches over 192 frames.
  After those runs the delivered composite changed in source, not yet verified on an engine: it is converted to YUV
  with the source's own colour matrix and range and carries the source's colour tags (it was untagged BT.601, which
  shifted the whole frame's colour against a BT.709 source); its audio is the source's over exactly the frames written,
  padded with silence when the source's audio ends early (before, the composite was cut at the audio's end, or was
  empty when the window started past it); a window with no audio gives a composite without an audio track, which
  `report.json` says under `audio`; and the composite is read back before the report is written, so a short encode
  fails the call instead of succeeding.
- `audio.voice_convert` converts a performance to another voice. Measured once: 0.19 s per input second for a 45 s
  48 kHz source with the model load, 0.13 s warm, peak 1.5 GiB. The output had the source's exact sample count, an
  overall lag of 57 samples, and every one of 15 stretches of speech within one frame.
- `audio.clean` removes steady noise and hum from a dialogue take and keeps its sample rate, channel count and number
  of samples. Measured once on one 40 s take with synthetic noise: `deepfilternet3` took 0.185 s per input second,
  peaked at 418 MB, raised the waveform signal-to-noise ratio from 11.9 to 17.5 dB and lowered the hum by about
  23 dB. `ffmpeg_afftdn` took 0.027 s per input second and lowered the waveform signal-to-noise ratio.

Use the first two only with the documented consent of everyone whose face or voice is used or replaced. The
[identity skill](../skills/render-box-identity/SKILL.md) sets out that boundary. The numbers and limits are in
[what's inside](ml-models.md#faces-and-voices), and the versions and licences in the
[third-party notices](../THIRD_PARTY_NOTICES.md). These measurements were made
by running each operation's worker module on a hosted machine. In the self-hosted image the install workflow's
identity check failed on this candidate, and its cause is not recorded here: not yet verified.

</details>

### Eleven tutorials

The repository holds eleven tutorials in `examples/` (see [examples/README.md](../examples/README.md)), each a world
with a `build.py` that renders it, checks every output against its `expected.json` and exports the world. This
candidate had ten, and all ten passed; the runs are under [Tutorials](#tutorials) below.

### Contributor guide and architecture reference

[CONTRIBUTING.md](../CONTRIBUTING.md) covers adding an operation, a tool or model, a skill or an example, and what a
contributor can run locally. [Under the hood](self-hosting.md#under-the-hood), on the self-hosting page, follows one
call through the engine and says which file guarantees what.

### Multi-object `video.segment` fix

A `video.segment` call that prompted two or more objects failed with `maskmem_features in conditioning outputs cannot
be empty`; one object worked. Each object is now run on its prompted frame before the next is added. Observed on a
hosted worker running the patched operation: both objects of a two-object case were tracked over all 48 frames, and
the one-object output stayed byte-identical. The image build now includes a two-object case.

### Self-hosting security hardening

An independent read-only review of the self-hosted engine found one high, five medium and five low issues. The high
issue, four of the medium ones and most of the low ones are fixed in source in this candidate.

<details>
<summary>What an operator can see</summary>

- **Stored inputs are read-only to an operation under isolation.** When the host block says `pidns` or `user`, an
  operation gets its inputs as links to the engine's checked copies, which it cannot change, and outputs and inputs
  are walked without following links. The engine's own operations never write an input in place: a page operation
  that adds a script to `index.html`, or a tool that writes beside its inputs, writes a new file under that name.
  Operations that run your own code (`sandbox.run`, `blender.preview`, `blender.render`, `manim.render`, and Blender
  sessions) get each input as a private writable copy instead, so a script that edits an input in place keeps
  working and the engine's copy is untouched. That copy costs one copy of each input per call (or per item); where
  the file system supports reflinks it is a clone and costs no extra space until written. In the first rc-4 runs the
  rule broke `web.capture` in the Docker image; that is fixed in source and not yet verified in CI.
- **A worker that keeps a project between calls no longer trusts a file's size and modification time.** An
  operation that owns its project tree could rewrite an input and set both back. Each input of such a call is now
  hashed again after the operation, every changed file is copied into the worker's own folder before upload (extra
  free disk equal to the changed outputs), and a call that fails, runs past its time limit or is cancelled leaves its
  inputs to be hashed again on local disk by the next call, which downloads only the ones whose bytes changed. This
  costs one local read of the project per call. It reaches the hosted service only once its worker image is rebuilt.
  Measured on a real project: not yet verified.
- **A full disk met by the worker itself ends the call `OP_DISK_FULL`**, with its result and log, when it happens
  while the worker places inputs (downloads and private copies) or copies outputs. Before, the worker stopped with no
  result and the call was retried as a lost worker.
- **Playlist and concat inputs are refused** for every operation whose inputs can reach FFmpeg: files that start
  like an HLS playlist or an FFmpeg concat script, or are named `.m3u8`, `.m3u`, `.mpd`, `.ffconcat`, `.avs` or
  `.vpy`. The exceptions are listed in [security](self-hosting.md#operations-that-run-your-code).
- **HLS and DASH packaging through raw FFmpeg arguments is gone.** `ffmpeg.run` refuses the `hls`, `dash`, `segment`
  and `tee` formats and playlist output names.
- An operation's whole process group is ended after every exit on Linux and macOS, not only at the time limit.
- A world copy stops at its declared size.
- [Security](self-hosting.md#what-it-protects-and-what-it-does-not) and [self-hosting](self-hosting.md) now state what each isolation level guarantees and
  list every operation that runs the caller's code.

The fifth medium issue stays: tenants on one engine share one operation user. That is documented as a convenience
for one team, not a security boundary.
A real FFmpeg run of the playlist refusal, a reverse-proxy setup walked end to end, and the root-only paths on Linux
outside the maintainers' build machine: not yet verified.

</details>

### One FFmpeg denoise method withdrawn

`audio.clean` no longer offers `ffmpeg_anlmdn`. The image's FFmpeg 9.0.2 crashed on it during the image build, which
is why both Docker routes failed on the previous candidate. `deepfilternet3` (the default, amd64 only) and
`ffmpeg_afftdn` remain.

### Setup retries tool downloads

`render setup` now tries a download up to four times when the source times out, drops the connection, or answers
HTTP 403, 408, 425, 429, 500, 502, 503 or 504. A 404, any other HTTP answer or a wrong checksum is not retried. On the previous
candidate one install job failed on a 403 from the Blender download and one on a tool download that timed out; on
this candidate the native and package jobs on Ubuntu and Windows passed. Whether a retry fired in
those jobs: not yet verified.

### `media.verify` measures audio length from the decoded samples

`decode.audio_seconds` is now the length of the audio stream decoded to 16-bit PCM (bytes over rate and channels),
not FFmpeg's progress time, which stops at the start of the last packet: for a 1.0 s Opus file (FFmpeg 8.0.1) the
old value was 1.007 s and the new one 1.0 s. A file with no audio stream reports no `audio_seconds` (it used to report the video's
length). The receipts of earlier candidates were made with the old measure. Not yet verified in CI.

### Supporting tools in the open Docker image

The light set of tools for `sandbox.run` scripts, each with a build check.

<details>
<summary>What is in it, and how its licences are handled</summary>

The open image now carries a set of supporting tools with no operation of their own, for scripts run by `sandbox.run`:
the ThorVG bindings, trimesh, OpenImageIO, OpenColorIO and colour-science; PySceneDetect, mido, pysubs2 and
OpenTimelineIO; librosa, beat_this with its `final0` and `small0` weights, and Roboflow trackers with supervision;
glTF Transform with meshoptimizer, Draco and sharp; the `vmaf` tool; FluidSynth as a separate program with the
MuseScore General SoundFont; Rhubarb Lip Sync on amd64 only; and the MediaPipe pose (lite, full) and hand landmarker,
Depth Anything V2 Small, YuNet and SFace weights. Every Python and npm package and every downloaded file is pinned
(FluidSynth and its SoundFont come from the distribution, at the version of the build day), and the build runs one small task with each tool and fails if it does not work. Measured on GitHub's 2 vCPU runners by installing each
tool into the candidate image: about 835 MB more on amd64 and 680 MB on arm64. An image with the set passed
each tool's build check on amd64 and arm64 on 27 November. These are tools, not verified operations; the numbers and
rules (FluidSynth only as its own program, no TimGM6mb, no Rhubarb on arm64) are in
[what's inside](ml-models.md#reference-the-light-set), and the licences in the
[third-party notices](../THIRD_PARTY_NOTICES.md). The hosted image carries
them since December 2026. Licence handling: FluidSynth is recorded as LGPL-2.1-or-later AND GPL-3.0-or-later, since the program is
linked with GNU readline; npm's WebAssembly build of sharp, which holds libvips statically, is deleted at build time;
the build fails if OpenImageIO's wheel has FFmpeg, libheif or LibRaw in it, or if any packaged library carries x264,
x265 or a GPL-configured FFmpeg. The licence texts of the permissive libraries linked statically into the OpenImageIO
wheel are not shipped yet.

</details>

## Tutorials

All ten have built from start to finish and passed every check their driver makes, in this repository's CI
on its Linux amd64 image of release candidate 16, a later build than the candidate 4 this page is written from, at
the CI size:

| Film | Passed |
| --- | --- |
| Weather in a Jar, Smoke and Silk | 29 November 2026 |
| One Day of Tides | 29 November 2026 |
| The Last Train, Hover Rally, A World from a Seed | 29 November 2026 |
| The Iris, The Chain Reaction | 29 November 2026 |
| Storm Front | 29 November 2026 |
| A Door Opens in the Courtyard | 29 November 2026 |

Six films were remade after that run, and each remake's tutorial passed in CI on a later candidate: Weather in a Jar,
Hover Rally, One Day of Tides, A World from a Seed, Storm Front and The Last Train. Rain joined later; its tutorial run is
not recorded here. No film has run at its review size or on arm64 in CI: not yet verified.

Before the films were rebuilt, four were run by hand, call by call, on a hosted engine, with every output downloaded
and checked against its SHA-256. One Day of Tides, Weather in a Jar and The Last Train have since been remade as
different films, so those three runs are of the earlier versions.

<details>
<summary>The four hand runs, and fixes to the tutorial jobs</summary>

- **The Iris.** Both versions rendered at 1280x720 after the visual polish: each master decoded to 384 frames, every
  sound cue landed on its sample, the close click moved by exactly 24,000 samples in version 1, and both VP9/Opus
  deliveries passed `media.verify`, while a deliberately wrong expectation failed it. Version 1 reused three of the
  four shots. The world export was not completed in that run; an earlier run exported and packed the world (above).
  The final review still found four small visual faults in callouts and the aperture readout. A change after it
  addresses some of them; that change has not been rendered: not yet verified.
- **One Day of Tides.** Both versions on a hosted engine: chart pages at desktop and phone sizes, explainer
  snapshots, both PDFs, and the VP9 explainer delivery (1280x720, 24 fps, 336 frames, passed `media.verify`). The
  explainer frames before the edited reading were byte-identical between versions, and the edit reached the chart,
  the explainer and the PDF table. The world, its export and the second-engine import were not run there: not yet
  verified.
- **Weather in a Jar.** Three cuts at 540x960: Cut A, Cut B, and Cut B in version 1. Each delivery had 360 frames and
  720,000 samples, all six boundary frames matched their references, the J- and L-cuts landed at 24,000 and 36,000
  samples (12,000 for Cut B's J-cut in version 1), the ducking error was 0.0 dB, and each passed `media.verify`. The
  1080x1920 review size and the world export: not yet verified.
- **The Last Train** (the earlier version, built from identity stages). Each identity stage was run on a hosted engine through its worker module: the cleaned and
  converted takes kept their sample counts, all four transcripts read the same line, the face was replaced in 179 of
  179 frames with no change outside the matte, and version 2's matte edit removed the 89,855 occluder pixels version 1
  had painted while only the composite was rendered again. All four deliveries passed `media.verify` (480 frames,
  20.0 s). Its occluder masks came from a recipe because `video.segment` hit the defect fixed above. The 1280x720
  review cut and the world export: not yet verified.

The install workflow's tutorial jobs, which build each tutorial end to end on two local engines, failed on the
previous candidate at the image build. On this candidate's first run, One Day of Tides, The Last Train and
The Iris failed at their first browser capture (above), and Weather in a Jar's driver sent a clip too large for one
world request; both are fixed in source, and the runs above passed.

The shared driver now asks the engine to cancel a call it stops waiting for (past its deadline or `--timeout`), and
The Last Train no longer sends a stage whose call failed again in each later version. The Iris and One Day of Tides
READMEs now start the second engine with `-e RENDER_PORT=8081 -p 127.0.0.1:8081:8081`: with the old `8081:8080`
mapping the second engine signed its links for port 8080 and the second import failed with HTTP 403.

</details>

## Known limits

- **Face replacement on an image without x264.** In the first rc-4 identity run, `video.face_replace` wrote its
  matte and composite as WebM and was then failed `OUTPUT_MISSING` for the MP4 names it had also declared. A call now
  declares only the files its parameters make, with the matte and composite in the image's default video. Not yet
  verified in CI.
- **No listening test.** No one has listened to a converted, cleaned or delivered take. The audio checks are
  measurements only.
- **Face replacement.** A still donor plate cannot move its mouth or eyes, so in a close-up the result reads as a
  mask. Past a head turn of about 45 degrees only a cheek patch is replaced. Identities do not survive a shot cut:
  run one shot per call.
- **No GPU or L4 evidence on a self-hosted install.** Everything there was measured on CPU, and no GPU operation is
  offered. What ran on the hosted Render Box's L4 machines is in [the ML set](ml-models.md#the-ml-set) and, for
  Blender, [Rain](films.md#rain).
- **A photo-to-3D tutorial is not included.** A planned photo-to-3D reconstruction tutorial needs a GPU for its dense
  reconstruction stage, and no runner or evidence exists for it.
- **World transfer from a hosted engine to a self-hosted one:** not yet verified.
- **Licence.** The engine's licence is a draft. Several third-party distribution questions are still open; see the
  [third-party notices](../THIRD_PARTY_NOTICES.md).
- **Generated tutorial media** (corrected 3 December 2026). On this candidate, Weather in a Jar carried a generated
  clip and The Last Train generated faces, images and voices, awaiting the generating service's output terms. Both
  films have since been remade, and their `CREDITS.md` files now say nothing in them was generated by a paid model.
- **Timeline interchange** (corrected 3 December 2026). The OpenTimelineIO 0.18.1 package read two cuts and wrote
  them back equivalent on the measurement runs; Weather in a Jar, which wrote those cuts, has since been remade
  without them. A round trip through an editing application: not yet verified.

## Upgrade notes

- Stop the engine and start the new version on the same data folder. Calls that were queued or running are picked up
  again, and open sessions are closed. See [self-hosting](self-hosting.md#capacity-disk-and-upgrades).
- For Docker, build the image again from this candidate and run the same `docker run` line with the same volume.
  Blender and OpenH264, if you enabled them, live on the data volume and stay.
- A call that names `method: ffmpeg_anlmdn` for `audio.clean` is now refused. Use `deepfilternet3` or
  `ffmpeg_afftdn`.
- A call that passes a playlist, concat script or similar list file to an operation whose inputs reach FFmpeg is
  now refused before FFmpeg runs. Send the media files themselves.
- `ffmpeg.run` arguments that write HLS, DASH, segment or tee output are refused. Package streams on your own machine.
- An operation that does not run your own code can no longer write into one of its stored inputs: write a new output
  file instead. A call whose fixed output name (for example `out/output.mp4` or `out/graph.svg`) is also one of its
  inputs is refused by name. Scripts in `sandbox.run`, Blender and Manim may still edit their inputs in place.
