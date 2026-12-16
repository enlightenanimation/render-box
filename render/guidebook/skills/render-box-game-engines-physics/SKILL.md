---
name: render-box-game-engines-physics
description: Simulate MuJoCo controllers, fit motion trajectories, and generate hair, crowd and fluid caches. Capture a Godot scene, a 2D game engine scene (Phaser, PixiJS, KAPLAY, PlayCanvas) or a physics toy (Rapier, Jolt) as film frames on Render Box through sandbox.run and web.capture. Load it when a person wants game-engine or physics motion rendered to video, before you pick an engine, and before you let any engine run on its own clock.
---

# Game engines and physics on Render Box

Read `render-box` first for the call flow, `render-box-timefunc` for the rule that a frame is a pure function of its
number, and `render-box-pages` before you capture a page. Frames are film, not slides: an engine draws a place, a
body and light, never a score, a health bar, a menu or any other interface on a frame.

Check the host's operation list for the simulation calls below. The game engine tools in the table run in
`sandbox.run` or a page given to `web.capture` on the **open image only**.
The image's second tool group carries these tools, and its build runs one small check of each; the recipes here have
not been run. Probe first: `ls /opt/tools/bin/godot /opt/tools/vendor`.

## Where the tools are

| Tool | Where | Notes |
| --- | --- | --- |
| godot 4.7.2 | `godot` on PATH | editor binary, no export templates; `--headless` runs scripts, Movie Maker writes PNG frames and a WAV |
| xvfb | `xvfb-run` | the display Godot's Movie Maker draws into (Compatibility renderer on a software GL driver) |
| rapier2d-compat, rapier3d-compat | `/opt/tools/vendor/rapier/rapier2d.mjs`, `rapier3d.mjs` | physics, WebAssembly inlined; `await R3.init()`, then `new R3.World({x, y, z})` and `world.step()` |
| jolt-physics | `/opt/tools/vendor/jolt-physics/jolt-physics.js` | physics, WebAssembly inlined; `await initJolt()`, `jolt.Step(1 / 60, 1)`; its layer tables need a setup the image check holds and this skill does not, so Jolt in a page is unproven |
| phaser, pixi.js, kaplay, playcanvas | `/opt/tools/vendor/`: `phaser/phaser.esm.min.js`, `pixi/pixi.min.mjs`, `kaplay/kaplay.mjs`, `playcanvas/playcanvas.min.mjs` | 2D and light 3D engines for a page |
| node | `/opt/tools/node/bin/node` | runs a physics bake without a browser |

Only five libraries (three 0.147.0, babylon, p5, d3, lottie) are copied beside a `web.capture` page for you; GSAP is not carried on the open image (refused `NOT_IN_IMAGE`). These
engines are not: a page that needs one must receive its files as inputs under `vendor/`, and you copy them out of
`/opt/tools/vendor` in an earlier `sandbox.run` (`mkdir -p out/vendor && cp -r /opt/tools/vendor/rapier out/vendor/`), then name the stored
files in the capture. Whether `web.capture` then loads them as modules is **not proven**: try one frame with
`web.snapshot` first, and report a refusal rather than work around it.

## Fast paths

1. **Godot to frames** ([`recipe.sh`](recipe.sh)): send the project as inputs under `proj/` (a `project.godot` with
   `renderer/rendering_method="gl_compatibility"`, a scene, a script). `sandbox.run {runtime: "bash", entry:
   "recipe.sh", argv: ["120", "30"]}` imports it, then runs `xvfb-run -a godot --path proj --rendering-driver opengl3
   --write-movie <absolute>/f.png --fixed-fps 30 --quit-after 120`. Movie Maker steps by `--fixed-fps`, so frame
   n is time n / 30 whatever the machine does: that is the determinism you need. Use an absolute `--write-movie`
   path: a relative one is read against the project folder. The recipe encodes `out/film.webm` from the PNGs and
   keeps the WAV Godot wrote beside them.
2. **Physics baked, then drawn** ([`bake.mjs`](bake.mjs)): run the engine once in `node`, step it a fixed number of
   times, write every step's positions (the start pose first) to `out/bake.js` as `window.BAKE = {...}`, load it with a script tag (a `fetch` is async and fails the timefunc `network` rule), and let the page index that array by frame, clamped to its last entry. This is
   timefunc rule 3 (never carry state between frames) and needs no engine in the page. Rapier at its default
   step is 60 steps a second; the image build ran 120 steps twice and got the same height both times, which is the
   repeatability to check again here.
3. **A 2D engine in a page**: stop its own loop and advance it from the frame number. Phaser: `game.loop.stop()`, then
   `game.step(t, dt)` with `t` from a fixed clock. PixiJS: `autoStart: false` in `app.init`, then `app.render()`
   for frame n. PlayCanvas: `app.autoRender = false`, then `app.update(1 / 30)`, `app.frameStart()`, `app.render()`, `app.frameEnd()` (the image check did exactly this) for frame n.

## MuJoCo simulation, control and parameter fitting

Choose by when the action is known. Keep the MJCF model, its meshes, timestep, units and seed with every result.

- **Fixed actions across many initial states.** Use `physics.batch` on GPU. Supply `model`, `steps`, `stride`
  and either a `rows` JSON file of initial positions, velocities and controls or a seeded `count` with noise.
  Controls stay fixed. Leave `determinism` at `ALL` for repeatability. Include penetration, energy, limits and
  speed in `measures`. A `PHYSICS_OVERFLOW` needs larger buffers or a smaller batch. Inspect `out/report.json`
  for unstable rows before selecting `export_row`. Request `frames` and `frame_row` to inspect the chosen state.
- **Actions chosen from observations.** Use `physics.control` with the same model and mesh files across a
  session of that family. Begin with `reset`, observe with zero `steps`, then send one `ctrl` value per actuator
  for the next interval. Check `out/obs.json` for time, sensors, contacts, warnings and divergence. Compare
  `from_state` with the prior `state`. A changed model or a diverged state restarts the run. Close the session.
- **Recover unknown parameters.** Give `physics.fit` the `model`, a `target` and a `fit` file listing parameter
  names, bounds (`lo`, `hi`) and initial values (`init`). Targets can be `rows.npz` from a simulation or named
  points in `render.tracks.v1`. Align sample times to the model timestep. Read `out/fit.json` for values at
  bounds. Inspect `dt_half_m` before accepting `out/model_fit.xml`, since a coarse step can hide a poor fit.
- **Compare motions.** Pass `target` and `candidate` to `measure.trajectory`. Include `model` for NPZ replay,
  select the appropriate rows and match point names and units. In `out/metrics.json` verify finite positions,
  matched points and `rms_m` within `tolerance_m` (default 0.01 m). Inspect `max_m` for a short excursion the
  mean hides. Use the score as a reward only after the correspondence is valid.

## Motion for strands, crowds and particles

Choose a seed, steps and sampling stride. Inspect `out/measures.json` by row before using a cache.

- `hair.batch` pins strand roots to a spherical head. Set `center`, `radius`, `length`, `wind` and `head_sway`.
  Check root drift, head penetration and stretch. Raise `iterations` for stretch above 0.1. Set `export_row`
  to save the matching `hair.obj` and `hair.pc2` in `out/cache/`.
- `crowd.run` takes a `render.crowd.v1` file in `crowd`. Give each group spawn and goal rectangles, speeds,
  radii and variants. Check reached and stuck shares, collisions and obstacle penetration. Widen blocked
  routes before increasing steps. Select `export_row` for `out/cache/tracks.json`.
- `orbit.run` takes a `render.orbit.v1` file in `orbit`: bodies with mass, position, velocity and radius, and
  impulsive `burns`. Check `energy_drift_rel` before any period or separation; halve `dt` when it grows. Rows
  need `jitter`. Select `export_row` and `export_scale` for `out/cache/tracks.json`.
- `mesh.fracture` cuts `box` or a convex `mesh` into `pieces` Voronoi pieces, clustered at `impact`. Check
  `volume_error_rel` in `out/pieces.json`, then run `out/fracture.xml` with `physics.run`; add
  `impactor_radius`, `impactor_mass`, `impactor_pos` and `impactor_vel` to throw a sphere at it. For a Blender film of the fall, give `out/pieces/*.obj` to `blender.rigid_drop` and check `min_z_m` and `settled` in its report before rendering `out/drop.glb`.
- `particles.batch` takes a three-count `block`, `spacing`, `height` and initial `velocity`. Use `mpm` for
  water in metres with Z up. The `sph` solver uses its own units with Y up. Check divergence in `out/rows.npz`
  and floor leakage and spread in the measurements before sending sampled positions to a renderer.

## Toy recipes: joints, belts, agents, bakes

A toy bakes its own fixed-step run in `sandbox.run` (node with the vendored Rapier, or NumPy), then `web.capture`
films it. Keep one seed, one step and a frame count equal to the steps you sampled.

- **Joints and motors (doors, drawers, flippers, cranks).** Rapier: `R3.JointData.revolute(anchor1, anchor2, axis)`
  or `.prismatic(...)` with `setLimits(lo, hi)`, made by `world.createImpulseJoint(data, body1, body2, true)`;
  a motor is `joint.configureMotorVelocity(speed, damping)` or `configureMotorPosition(target, stiffness, damping)`.
  Godot: `HingeJoint3D` or `SliderJoint3D` with its motor enabled. Robot-grade joints go to `physics.run`.
- **Factory toy (belts, sorters, a press).** A belt is a fixed sensor collider; each step every carton touching it
  gets the belt's speed along it (`body.setLinvel`), keeping its vertical speed. A sorter arm is a kinematic body
  moved on a timetable. For throughput over a shift, run the same stations in `line.flow`.
- **Agents (boids, a market, a traffic light).** `crowd.run` with group `waypoints` and timed `gates` gives
  walkers that queue at a closed door; a flock is a NumPy loop (separation, alignment, cohesion) in `sandbox.run`.
- **Molecule toy.** A Lennard-Jones box in NumPy with velocity Verlet and periodic walls; check total energy each
  sample. Real chemistry goes to `chem.run`.
- **Heat toy.** `heat.grid` with `frames` draws the field on one colour scale; a page replays its `out/rows.npz`.
- **Tracks out of a bake.** Write `render.tracks.v1` (`{"schema", "fps", "frames", "up", "tracks": {id: {"pos":
  [[x, y, z]...], "quat": [[w, x, y, z]...]}}}`) from the bake, so a film or a Foley pass reads the same motion.

## Mistakes people make

- **Letting an engine run on real time.** KAPLAY starts its own animation-frame loop on the wall clock, so a capture
  needs a time shim written by you; prefer Phaser, PixiJS or PlayCanvas when you can choose. A page whose two
  snapshots at the same `at` differ is on the wall clock: fix that before any capture.
- **Reading physics by playing it.** `world.step()` called from a draw loop depends on how often the page draws. Bake
  it, or step from frame 0 to frame n inside the draw function at a fixed step.
- **A relative Godot movie path**, or a project that was never imported (`godot --headless --path proj --import`
  first, or the first run draws nothing).
- **Choosing another Godot renderer.** The image checked only the Compatibility renderer (`gl_compatibility`) under
  Xvfb, and no GPU is offered for Godot, so do not set another.

## Prove it

- Same inputs twice give the same frames: compare two PNGs at one frame number (the image check counted distinct
  frames: more than half of 60 must differ, and none may be tiny or blank).
- Frame count: `ffprobe` the encoded film and compare to `--quit-after`.
- Godot's WAV length against frames divided by fps (the image check allowed 0.2 s).
- For a bake, print the final resting height; the image check wanted a dropped ball to rest between 0 and 1.
- Cost the repository states: Godot under Xvfb 0.264 CPU seconds a 1280 by 720 frame on amd64; Rapier 0.0035 CPU
  seconds a step with 1000 balls; Phaser 0.32, PixiJS 0.212 and PlayCanvas 0.473 CPU seconds a page frame.

## Cannot do

No game logic that waits for a person's input, no networked play, no export of a standalone game, no GPU rendering.
Godot cannot render here without `xvfb-run`, and its audio is what the project plays, not a mix.

## Do not

- Do not leave a menu, a counter or a debug overlay on any frame.
- Do not run an engine you have not checked for a fixed clock: seek order is not play order.
- Do not claim a physics scene is accurate: it is repeatable, which is all the build checked.

## Choosing and checking image components

`mink` expresses differential inverse kinematics tasks. `qpsolvers` supplies the solver interface and `daqp` can solve small dense quadratic programs. If a target stalls, check bounds and residuals before increasing gains. Keep reset seeds and action ranges explicit when comparing a `gymnasium` environment with a `robosuite` task. Compare joint states separately from pictures. `mesa-vulkan-drivers` supplies software Vulkan for CPU rendering, so a slow frame alone tells you little about physics stability.
- Measure and track: `measure.dynamics` on a `physics.run` trace says whether a motor can make the motion (`within_limits`, joint `peak_Nm`); MyoSuite muscle models sit in `/opt/tools/share/robot-models/myo_models`; `video.tag_poses` (AprilTag 36h11, `pairs`) gives a real hinge's angle or slide's travel for `physics.fit`; `video.people_track` then `track.ground` (four floor marks) gives a real crowd's tracks in metres for `crowd.run`; pages load MuJoCo 4.0.1 WebAssembly from `/opt/tools/vendor/mujoco/mujoco.js`. Orbits: `orbit.tle` seeds from TLEs, `orbit.transfer` plans the burns, `orbit.run` checks them. Cells: `mjcf.conveyor` writes a belt, `measure.clearance` checks fences and keep-out zones. Cracks, exploded views and thermal checks: `fracture.crack` grows a crack in a plate from the material's toughness (`G_c`), so the path is predicted, not drawn; sweep `G_c_values` or fit `target_break_time_s` to a test. `mesh.explode` turns an .obj's parts into an exploded view keyed a frame and a capped section cut for `blender.render`. `thermal.register` lays a thermal camera's whole clip on a `heat.grid` solve by four marks and reports the RMS and gain. `physics.fit` also fits a contact's bounce (`geom_timeconst`, `geom_dampratio`). `orbit.tle` reads two-line elements with `sgp4`.
