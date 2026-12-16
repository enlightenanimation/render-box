---
name: render-box-policy-or-controller-evaluation
description: Measure how good a controller is: success rate with an interval over seeded episodes, supporting metrics and the failures shown, for a policy file, a scripted controller or an MPC. Use it for "how good is this policy", "does A beat B", "did this change break it". Not for building the judge for other people's work, stress-testing a mechanism with no controller, or checking a simulation against theory.
---

# Policy or controller evaluation

Use it when a person has a controller (a policy file, a scripted controller, an MPC) and asks how
good it is, whether A beats B, or whether a change broke it. The product is a report: success rate with
an interval over seeded episodes, supporting metrics, and the failures shown.

Not for: building the judge for other people's work (`render-box-benchmark-task-with-verifier`), stress-testing a
mechanism with no controller (`render-box-parameter-sweep-robustness-and-design-optimisation`), or checking a simulation against theory
(`render-box-validation-against-experiment-or-theory`).

## What done looks like

1. The protocol written down: task, success predicate, initial-state distribution or stored initial
   states, episode length, seeds, number of episodes.
2. Success rate with a **95% interval**. Size by the interval wanted: 50 episodes gives about +/- 14
   points at 50%; 100 gives +/- 10; 400 gives +/- 5; 500 gives +/- 4.4.
3. Beyond success: time or steps to success, a progress or stage metric, and cost counts (contacts
   over a force limit, joint-limit hits, penetrations) from the recorded states.
4. For a comparison: the same seeds for both, the difference with its interval, and for learned
   policies at least 3 training seeds aggregated by interquartile mean with a bootstrap interval.
5. Failures described: the three most common, each with frames.
6. Reproducible: the same call gives the same numbers.

## What today's operations cover

- `physics.measure` re-measures a saved trace without stepping: upright and fallen, displacement and
  path length, energy drift, deepest penetration and its time, contact events (pair, force, impulse),
  joint-limit overshoot, peak speed, cloth strain; it judges each row stable or not and renders
  verification frames. That is the **safety and physics half** of an evaluation, for any rollout
  recorded as `rows.npz`.
- `physics.batch` and `physics.run` produce those traces for thousands of starts, but with `ctrl`
  held: valid for open-loop controllers, fall tests and passive stability, **not** for a policy.
- `physics.control` runs a policy in the loop for one world: correct, and slow.
- `measure.trajectory` scores tracking against a reference (RMS, max, a score in [0, 1]).
- `env.rollout` runs a policy (`policy.py`, `actions.npz`, or a `policy.json` with `weights`) in the loop of a
  robot environment package, whose `hidden/success.json` is the success predicate: per-episode success, return,
  steps and divergence, and the rate with its Wilson 95% interval. Missing: frames of the failures.

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. Stability gate: `physics.run` on the scene with `penetration`, `energy`, `limits`, `speed`.
2. Open-loop or passive question: `physics.batch` with `count` and noise, read `report.json`.
3. Closed loop today: a `physics.control` session per episode (reset with seeded state, step at the
   control interval, log `obs.json`); a `sandbox.run` script computes success and the Wilson interval.
4. `env.rollout {package, policy, episodes | count and seed, record: "states"}` writes `metrics.json`
   (`success_rate`, `success_interval_95`, `no_divergence`, `success_pass` against `min_success_rate`; `pass` needs
   both) and `rollouts.npz` (success, returns, steps and diverged by episode, and the recorded states).
5. `physics.measure` on the recorded rows with other measures or another body; `measure.trajectory`
   for tracking tasks.
6. Report: table, interval, failure frames (`image.sheet`).

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (success share with a 95 percent interval over 100 fixed seeds; a difference counts only when it exceeds the interval) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (step 2500 of every row; the same seeds every version) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with policy or controller evaluation"}`; `docs_list {q: "what number passes for policy or controller evaluation"}`; `docs_list {q: "what should I do first on policy or controller evaluation"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/scene.xml` · `src/conditions.json` · `src/score.py` · `assets/<the policy or controller under test>`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `physics.batch {model: "src/scene.xml", count: 100, seed: 7, qpos_noise: 0.02, steps: 2500, measures: ["upright", "limits", "penetration", "speed"]}` as saved in the recipe; writes 100 rows of traces and `report.json`; minutes on CPU.
**Judge.** At step 2500 of every row, `physics.measure`: the success measure a row; share with its 95 percent interval; 0 unstable rows. Paired with the earlier version on the same 100 seeds. Look at frames of one pass and one fail: the measure says what the frames show. Compare with the parent version at the same steps and seeds: `measure.trajectory` between the two traces shows where they part. A fail names its cause and the direction of the next change.
**Ladder.** 1 one episode watched — check: the measure agrees with what the frames show · 2 100 fixed seeds — check: interval width stated; 0 unstable rows · 3 a table of conditions (payload, friction, start) — check: each condition's share with its interval · 4 comparison with a baseline (lookup) — check: paired on seeds; the difference exceeds the interval · 5 failure classes filmed (lookup) — check: each class has one replayable seed. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | none | Wilson 95% interval on success; same seeds give the same result twice |
| Dexterous hand | core | none | interval on success; drops counted from contact loss |
| Bimanual and mobile manipulator | core | none | interval on success; stage reached per episode |
| Wheeled and tracked robot | core | none | interval on success; SPL in [0, 1] |
| Humanoid | core | none | interval on fall rate; `physics.measure` upright agrees |
| Quadruped and legged robot | core | none | interval on fall rate over 100 seeds |
| Drone and aerial vehicle | core | no simulator operation for this system (`physics.batch` / `physics.run` (thrust as site actuators; no rotor aerodynamics)) | interval on crash rate |
| Road vehicle and driving | core | none | interval on collision rate |
| Custom mechanism and hardware design | works | none | peak torque and force under ratings in every seed |
| Boat and underwater vehicle | works | no simulator operation for this system (`sandbox.run` (own hydrodynamic model); no buoyancy or drag operation today) | interval on error |
| Rigid bodies and contact | works | none | IQM with bootstrap interval |
| Articulated objects and furniture | works | none | interval; unseen set reported apart |
| Crowds, traffic and agents | works | none | interval over seeds |
| Human body and biomechanics | works | none | interval on success |

Rare: Soft and continuum robot, Cloth, rope and thin shells, Soft bodies and elastic solids, Liquids, Smoke, gas and aerodynamics, Granular material and powders, Heat and diffusion, Orbits and many-body gravity. No fit: Fracture and destruction, Structures under load, Molecules and particles, Waves, optics and fields.

## Add complexity in this order

Nominal starts → wider start distribution → disturbances → parameter randomisation → held-out objects
or terrains → long-horizon chains → a second simulator.

## Sub-kinds

Success-rate evaluation of manipulation · locomotion (fall rate, tracking error, cost of transport,
push recovery) · tracking controllers (RMS against reference) · A/B comparison and regression test ·
robustness sweep (one parameter at a time) · navigation (success, SPL, collisions) · driving (route
completion, infractions) · evaluation of the evaluation (does the simulated score rank policies as
the real one does).

## How it is verified

Interval reported and sized to the claim; same seeds reproduce; the success predicate tested on a
known success and a known failure; two engines agree; aggregate statistics from a tested routine
(rliable's interquartile mean and stratified bootstrap).

## Benchmarks that exercise this

LIBERO (10 tasks a suite, 50 episodes each, stored initial states) · Meta-World (MT10, MT50) ·
robomimic (50 rollouts a checkpoint, 3 seeds) · ALOHA sim · ManiSkill 3 (success once, success at end)
· SimplerEnv (sim-real rank agreement) · CALVIN (chain length) · RoboArena and RoboEval (protocol
design) · THE COLOSSEUM and LIBERO-Plus (perturbation axes) · Safety-Gymnasium (cost beside reward) ·
MuJoCo Playground, HumanoidBench, DeepMind Control Suite · highway-env, CARLA Leaderboard, Habitat
ObjectNav for vehicles and navigation.

## Toolkits

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

First: rliable (Apache-2.0; small enough to vendor), LeRobot's `lerobot-eval` (Apache-2.0), LIBERO
(MIT), gym-aloha (Apache-2.0), Gymnasium (MIT), ONNX Runtime (in image). Read for method: SimplerEnv,
ManiSkill 3's metrics, Open RL Benchmark for reference curves. Refused: RLBench (custom licence,
CoppeliaSim), BEHAVIOR-1K (needs Isaac Sim).

## Practice from public guides

Read from the guides named in `SOURCES.md` and written in our own words; not yet confirmed by a run here.

- Teaches: each episode runs its simulator as a server of its own; resets are seeded; scoring uses the benchmark's native predicates; every episode leaves a receipt. Runtime self-check without a model: a no-op episode must fail, and a recorded successful episode replayed must succeed and end at the same joints. Equal seeds alone do not guarantee equal layouts.
- Loop place: judge.
- Teaches: rebuild a benchmark's scenes, resets, controller, step limits and success checks without its privileged interfaces; a fixed seed gives one layout while the source benchmark redraws each trial, so say which; reset steps do not count against the step budget (1,000 steps for nut assembly).
- Loop place: define, judge.
- Teaches: the same runtime pattern for kitchen tasks with articulated fixtures and native scoring.
- Maps to: Policy or controller evaluation | Articulated objects and furniture.

## Not available yet

`env.rollout` writes no frames of a failed episode: render them from its recorded states, or say the step cannot
be done yet.

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.
