---
name: render-box-digital-twin
description: Keep a simulation true to one particular real system over time: the model, its parameters with uncertainty and the logs that justify them under version, with a rule for when to fit again. Use it for "keep this arm's model matched to its weekly logs", "track how this machine's friction drifts". Not for a one-off reconstruction, a one-off fit, a live dashboard or a running service.
---

# Digital twin

Use it when a simulation has to stay true to one particular real system over time: the same robot
next month, a machine as it wears, a structure as it is loaded. A twin is three things kept under
version: **the model**, **its parameters with uncertainty**, and **the logs** that justify them, plus
a rule that says when the parameters must be fitted again.

Not for: a one-off reconstruction (see `render-box-real-to-sim-reconstruction-and-scene-capture`) or a one-off fit (*System
identification*); a live dashboard or a running service (the engine is stateless: a twin here is
files in a world, updated by calls); a 3D model with no physics, which is a scan.

## What done looks like

- **Replay error** on the newest log, per channel, beside the noise floor of the last accepted fit.
- **A drift verdict**: inside the band, or outside for N logs in a row, with the channel named.
- **A parameter history**: each version with date, the logs used, held-out error, and the reason
  for the change (payload, wear, temperature, repair).
- **One prediction checked**: before a new log is read, the twin predicts it; the error is recorded.
- If the twin judges controllers: simulated against real success rates across several policies,
  Pearson r and mean maximum rank violation, with intervals.

## Define the target first

Which decision will the twin support (a what-if before running the robot, a fault alarm, a policy
evaluation, a maintenance date)? That fixes the channels to log, the rate, the accuracy needed and
how stale the parameters may get. State the acceptance band in the channel's own unit.

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. **Model.** From CAD or a model library, or from `render-box-real-to-sim-reconstruction-and-scene-capture`. Same joint names
   and units as the real system's logs.
2. **Same interface.** The real system and the model take the same command and report the same
   state (the shadow pattern): then one log format serves both.
3. **Ingest logs.** *Today:* convert to arrays in `sandbox.run` (CSV, or the model's `rows.npz`
   layout). *With a log-ingest operation (not built):* MCAP, rosbag2, PX4 ULog, CSV and LeRobot episodes become
   one aligned table with gaps, clock offset and sample rate reported.
4. **First fit.** Run `render-box-system-identification-and-parameter-fitting` on a first set of logs; keep one log out. Store
   parameters, intervals and held-out error as version 1 (`world_*` versions).
5. **Replay each new log.** Start the model at the log's first state, apply the logged commands
   (`physics.control` or `physics.run`), compare with `measure.trajectory`; compare two run records
   with `measure.replay`.
6. **Decide.** Residual inside the band: append the log. Outside once: flag, do nothing. Outside
   for several logs: check the sensor first (a stuck or biased channel shows in one channel only),
   then re-fit only the parameters that channel depends on, validate on held-out logs, store a new
   version with its reason.
7. **Use it.** What-if runs branch from the current version (`physics.batch` for a sweep); results
   name the parameter version they used.
8. **Review artefact.** Real and simulated channels on one timeline (plots today; a Rerun `.rrd`
   file *to add*).

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (replay residual of every new log inside the agreed band; each result names its parameter version) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (every sample of each replayed log) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with digital twin"}`; `docs_list {q: "what number passes for digital twin"}`; `docs_list {q: "what should I do first on digital twin"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/twin.xml` · `src/params/<version>.json` · `src/band.json` · `assets/logs/<log files>`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `physics.run {model: "src/twin.xml", rows: "assets/logs/latest.npz", steps: 5000, stride: 5, measures: ["energy", "limits"]}` as saved in the recipe; writes the replay trace and `report.json`; under a minute a log.
**Judge.** `measure.trajectory` of the replay against the log: residual inside the band of `src/band.json` on every channel. Channel names and units equal the log's in 100 percent of channels. Look at real and simulated channels on one timeline. Compare with the parent version at the same steps and seeds. A fail names its cause and the direction of the next change.
**Ladder.** 1 same interface, one log replays — check: channel names and units match 100 percent · 2 first fit with a held-out log — check: residual inside the band · 3 new logs appended — check: each inside the band, or flagged with its channel · 4 drift found and re-fitted (lookup) — check: the new version beats the old on held-out logs · 5 what-if branches (lookup) — check: every result names the parameter version it used. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | no log ingest, no replay with recorded controls | replay residual stays inside the band of the last accepted fit on new logs; held-out log error reported with each version |
| Bimanual and mobile manipulator | core | no log ingest | replay residual stays inside the band of the last accepted fit on new logs; held-out log error reported with each version |
| Wheeled and tracked robot | core | no log ingest, no filter | replay residual stays inside the band of the last accepted fit on new logs; held-out log error reported with each version |
| Custom mechanism and hardware design | core | none: `fmu.run` runs the plant model | replay residual stays inside the band of the last accepted fit on new logs; held-out log error reported with each version |
| Drone and aerial vehicle | core | no ULog/MCAP ingest | replay residual stays inside the band of the last accepted fit on new logs; held-out log error reported with each version |
| Road vehicle and driving | core | no log ingest | replay residual stays inside the band of the last accepted fit on new logs; held-out log error reported with each version |
| Heat and diffusion | core | none: `fmu.run` runs the plant model | replay residual stays inside the band of the last accepted fit on new logs; held-out log error reported with each version |
| Structures under load | core | no FEM op; no modal identification | replay residual stays inside the band of the last accepted fit on new logs; held-out log error reported with each version |
| Dexterous hand | works | no tactile sensor model | replay residual stays inside the band of the last accepted fit on new logs; held-out log error reported with each version |
| Humanoid | works | no log ingest | replay residual stays inside the band of the last accepted fit on new logs; held-out log error reported with each version |
| Quadruped and legged robot | works | no log ingest | replay residual stays inside the band of the last accepted fit on new logs; held-out log error reported with each version |
| Boat and underwater vehicle | works | no hydrodynamic model | replay residual stays inside the band of the last accepted fit on new logs; held-out log error reported with each version |
| Rigid bodies and contact | works | no pose tracking over time | replay residual stays inside the band of the last accepted fit on new logs; held-out log error reported with each version |
| Articulated objects and furniture | works | no tag pose stream | replay residual stays inside the band of the last accepted fit on new logs; held-out log error reported with each version |
| Soft and continuum robot | works | no model op | replay residual stays inside the band of the last accepted fit on new logs; held-out log error reported with each version |
| Orbits and many-body gravity | works | no propagator op | replay residual stays inside the band of the last accepted fit on new logs; held-out log error reported with each version |
| Crowds, traffic and agents | works | no ingest | replay residual stays inside the band of the last accepted fit on new logs; held-out log error reported with each version |

Rare: Cloth, rope and thin shells, Soft bodies and elastic solids, Liquids, Smoke, gas and aerodynamics, Granular material and powders, Fracture and destruction, Waves, optics and fields, Human body and biomechanics. No fit: Molecules and particles.

## Add complexity in this order

Offline replay of one log → versioned parameters with a drift rule → several logs and held-out
checks → state estimation between samples (a Kalman filter, FilterPy *to add*) → parameters
tracked as slow states → surrogate for speed → plant models supplied as FMUs (`fmu.run`, FMI 2 or 3 through FMPy) → policy-evaluation twin with rendered cameras.

## Sub-kinds

- **Robot shadow twin:** joint logs replayed, actuator parameters tracked.
- **Evaluation twin:** reconstructed scene with rendered cameras, used to rank policies.
- **Machine or mechanism twin:** encoder and current logs; friction growth is the wear signal.
- **Structural or thermal twin:** modal frequencies or temperatures; stiffness or heat-transfer
  coefficient is the tracked parameter.
- **Plant twin from an FMU:** the model arrives from another tool; fitting and replay happen here.

## How it is verified

Prediction before observation, every time. Held-out error stored with each version. A seeded fault
test: change one parameter in simulation, generate a log, and confirm the drift rule names it. For
evaluation twins, the correlation with real outcomes.

## Toolkits

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

Today: `physics.run`, `physics.control`, `physics.fit`, `measure.trajectory`, `measure.replay`,
world versions. To add (see `toolkits/digital-twins.md`): MCAP and LeRobot readers, pyulog, Rerun,
FilterPy, FMPy, SALib, MuJoCo's a system-identification operation (not built). Refused with the open route: Omniverse and Isaac Sim
(MuJoCo for physics, splats or Blender for pixels, MJCF or OpenUSD for exchange, MCAP logs, Rerun
for review). Platforms that must run as services (Eclipse Ditto, OpenTwins) are not adopted; their
record shape (reported, desired, revision, time) is.
- `log.read` turns the robot's log (MCAP, ROS 1 bag or PX4 ULog) into one table of numbers a topic (out/series/<topic>.csv, t in seconds) for the fit and the replay.
- `filter.state` smooths a log.read table (Kalman and RTS) or fuses wheel odometry, a gyro and position fixes (planar_odometry EKF) before the fit.

## Benchmarks that exercise this

- **SimplerEnv**: the published measure of an evaluation twin: simulated against real success rates across policies (Pearson r, mean maximum rank violation).
- **PolaRiS**: the same question for generalist policies on scanned scenes (Isaac Sim; reference only).
- **AlpaSim, HUGSIM, NeuroNCAP**: closed-loop driving in reconstructed scenes; the twin is the reconstructed street.
- **FMB**: real multi-stage manipulation with human-observed stage success; the real side of a twin comparison.

## Not available yet

`fmu.run` runs an FMU and `log.read` ingests logs. No operation exists yet for these, which the text marks (not built): a system-identification operation. Where a step names one, take the route it gives for today, or say
the step cannot be done yet.

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.

Procedure in the world tree: `procedure.md` beside this page.
