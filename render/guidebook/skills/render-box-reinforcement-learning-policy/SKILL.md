---
name: render-box-reinforcement-learning-policy
description: Train a controller by trial in simulation and prove it over seeds: a walking gait, a hover, a reach, a balance, a game-like control task, ending in a small policy file and its success rate. Use it for "teach this quadruped to walk", "learn to balance the pole", "train a reach policy for this arm". Not for a motion that code can write down, a collision-free path, or a task that already has demonstrations.
---

# Reinforcement learning policy

Use it when a person wants a controller **learned by trial in simulation**: a walking gait, a hover,
a reach or an in-hand rotation, a balance, a game-like control task. The product is a small policy
file and the evidence that it works over seeds.

Not for: a motion that can be written down (`render-box-scripted-controller-and-trajectory`), a path through free
space (`render-box-motion-planning-and-inverse-kinematics`), a task with demonstrations already in hand (Imitation
learning from demonstrations), or parameter search with no feedback loop (`render-box-parameter-sweep-robustness-and-design-optimisation`).
Reinforcement learning is the costly route: take it when no one can write the controller.

## What done looks like

1. A task file with a **success predicate separate from the reward** (object within 2 cm, no fall for
   20 s, tracking error under 0.2 m/s).
2. `policy.onnx` under 50 MB whose output equals the training framework's on 100 recorded
   observations to 1e-5.
3. Success over at least 100 seeded episodes on **MuJoCo C**, not only on the training engine, with a
   95% interval (100 episodes at 90% gives about +/- 6 points).
4. The learning curve with every reward term logged apart, and the result of 3 training seeds for
   any claim that one setting beats another.
5. `physics.measure` on the evaluation rows: no row unstable (penetration, limits, speed).

## Define the target first

Write before any training: the success predicate; the observation list with units and what the real
robot can actually sense; the action meaning (joint position targets around a default pose, scale 0.25
to 0.5 rad, is the usual legged choice); control rate (50 Hz policy over a 500 Hz to 1 kHz simulation);
episode length; the budget. Budget by published numbers: a quadruped joystick policy about 10 min on
one RTX 4090 with thousands of worlds; a humanoid under 30 min on two; CPU PPO on a pendulum-to-reacher
task minutes to an hour on 16 cores; humanoid manipulation hours (does not fit one call).

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. Try the model: `physics.run` with `measures: ["penetration","energy","limits","speed"]`; fix an
   unstable model before anything learns on it.
2. Random-action check: `physics.batch` with `count` 1,024 and `qpos_noise` shows which start states
   fall or explode (`report.json` stability). A task whose random starts are unstable trains badly.
3. Small tasks: `policy.train` with `method: search` (augmented random search, NumPy on CPU, one world at a time)
   trains a linear or small tanh policy on the package's reward terms; `out/training.json` holds the return each
   iteration. A predicate alone pays only on success: give the package reward terms first.
   Write the reward on the quantity the judge reads (a balance judged by the tip's gap to its target pays on that
   gap, not on the angle), bounded so every live step pays more than a fall, for example 0.5 + 0.5 / (1 + (gap /
   width)^2) with the width a few times the tolerance: an unbounded penalty pays for falling early, and a width at
   the tolerance gives a start far off no signal. Normalise each observation by its spread over random-action
   rollouts, and size the search to the gains the task needs: a cart-pole balance needs normalised gains of tens
   to hundreds, which noise and step of about 5 reached in 270 iterations of 16 directions; 0.5 in raw units
   stalled. Before training, solve the linear-quadratic regulator on the linearised model with cost on the judged
   quantity: it is the floor a linear policy can reach, and a target under it needs another start or policy.
4. To add: a reinforcement-learning training operation (not built) for PPO or SAC over thousands of worlds on
   the G4, kernel cache reused, checkpoint in and out so a long run chains calls.
5. Evaluate: `env.rollout` with `policy: policy.json` and `weights: weights.npz` over 100 seeded resets (`count`,
   `seed`), reading `success_rate`, its Wilson 95% interval and `mean_return`.
6. Re-measure the recorded rows with `physics.measure`; look at frames of the worst episode.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (success rate over 50 fixed-seed episodes at the asked level; return at least 3 times a random policy's) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (the same 50 evaluation seeds every version; the same training step counts) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with reinforcement learning policy"}`; `docs_list {q: "what number passes for reinforcement learning policy"}`; `docs_list {q: "what should I do first on reinforcement learning policy"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/model.xml` · `src/env.py` (reward, reset, termination) · `src/train.py` · `src/eval_seeds.json`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `sandbox.run {entry: "src/train.py"}` as saved in the recipe; writes a checkpoint, `curve.json` and `eval.json`; up to 60 minutes on CPU.
**Judge.** From `eval.json` on the 50 fixed seeds: success rate and return with their spread over 3 training seeds. `physics.measure` on the recorded evaluation rows: 0 limit violations, upright where it should be. Look at frames of the worst episode. Compare with the parent version at the same steps and seeds: `measure.trajectory` between the two traces shows where they part. A fail names its cause and the direction of the next change.
**Ladder.** 1 the model under random actions — check: under 1 percent of 1,024 random starts unstable · 2 smallest task with a dense reward — check: return at least 3 times a random policy's over 3 seeds · 3 the real task and reward terms — check: success on the 50 fixed seeds at the asked rate · 4 randomised starts and disturbances (lookup) — check: success falls by under 10 points · 5 export and replay (lookup) — check: the exported policy reproduces the evaluation within 1 point. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | none | success >= 90% over 100 seeded episodes; object within 2 cm of goal |
| Dexterous hand | core | none | rotations to target within 0.4 rad, consecutive successes per episode |
| Humanoid | core | none | tracks 1 m/s for 20 s without a fall in >= 95% of 100 episodes |
| Quadruped and legged robot | core | none | tracks commands within 0.2 m/s, falls < 5% of 100 episodes |
| Drone and aerial vehicle | core | `policy.train` searches a small policy one world at a time on CPU: no PPO or SAC, no thousands of worlds, no GPU; and no simulator operation for this system (`physics.batch` / `physics.run` (thrust as site actuators; no rotor aerodynamics)) | position error < 0.1 m at hover, all gates passed |
| Bimanual and mobile manipulator | works | none | success >= 80% over 100 episodes |
| Wheeled and tracked robot | works | none | goal reached within 0.2 m in >= 90% of episodes, zero collisions |
| Custom mechanism and hardware design | works | none | task metric met with actuator torque under the part's rating |
| Road vehicle and driving | works | none | collision rate < 2%, mean speed in band |
| Rigid bodies and contact | works | none | task return at the published level for the suite |
| Articulated objects and furniture | works | none | joint past 80% of range in >= 90% of episodes |
| Crowds, traffic and agents | works | none | mean delay under the fixed-time baseline |
| Human body and biomechanics | works | none | pose error under threshold; gait symmetry |

Rare: Boat and underwater vehicle, Soft and continuum robot, Cloth, rope and thin shells, Soft bodies and elastic solids, Liquids, Smoke, gas and aerodynamics, Granular material and powders, Heat and diffusion, Molecules and particles, Orbits and many-body gravity. No fit: Fracture and destruction, Structures under load, Waves, optics and fields.

## Add complexity in this order

Nominal physics and flat ground, dense reward, state observations → the real sensor set only → reward
terms for smoothness (action rate, torque, foot slip) → command ranges → start-state randomisation →
physics randomisation (see `render-box-sim-to-real-preparation`) → terrain or object variety by curriculum → images
last, and only by distilling a state-based teacher.

## Sub-kinds

Locomotion velocity tracking · motion tracking of a reference clip (another skill) · goal reaching
and manipulation with sparse success (needs HER or staged reward) · in-hand manipulation (asymmetric
critic) · classic control and toys · reward written by a language model (Eureka loop: several reward
programs, short fixed budget each, component statistics fed back, success metric fixed) · RL
fine-tuning of an imitation policy.

## How it is verified

Success predicate over seeds with an interval; **sim-to-sim**: the same ONNX on MuJoCo C within 5
points of the GPU engine; replay video of best, median and worst episodes; curve compared with a
published one on a standard task (Open RL Benchmark) before a new trainer is trusted; rerun with the
same seed gives the same evaluation result (`determinism: ALL` on the batch engine).

## Benchmarks that exercise this

MuJoCo Playground and mjlab (joystick tracking, getup, hand reorientation: success by tracking error
and falls) · Gymnasium MuJoCo and DeepMind Control Suite (return; DMC rewards bounded in [0, 1]) ·
Gymnasium-Robotics Fetch and Shadow Hand (sparse goal distance) · Meta-World (success flag per task) ·
HumanoidBench and the FastTD3 set (task return thresholds) · Walk These Ways, legged_gym, Unitree RL
Gym (need Isaac Gym: read for task design only) · Eureka and Language to Rewards (reward-writing).

## Toolkits
Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

First: MuJoCo Playground (Apache-2.0), mjlab (Apache-2.0), rsl_rl (BSD-3), Brax trainers (Apache-2.0),
Stable-Baselines3 with the zoo's hyperparameters (MIT), Gymnasium (MIT), ONNX Runtime (in image).
Later: SBX, FastTD3, Optuna, Eureka's method. Refused: Isaac Lab and Isaac Gym based code (the
simulator is company-licensed); mjlab is the open equivalent.
- `rl.train` trains by PPO or SAC on CPU in an environment package and writes the shared policy contract (policy.json, weights.npz) with the return curve in training.json; `env.rollout` scores it.
- `rl.train` also trains in another simulator through its step adapter: a `render.sim_env.v1` .json naming `crowd.run` drives one agent among the crowd, the rest giving way to it, with reward weights for progress, contact and effort. The same .json can name `vehicle.run` (a quadrotor's four rotor thrusts with ground effect, a Fossen boat, a Pacejka car or a wheeled robot), `orbit.run` (low-thrust orbit raising) or a reduced model: `reduced.thermal` (heaters in lumped zones), `reduced.pour`, `reduced.scoop` (grains), `reduced.cloth` (fold a sheet) or `reduced.soft` (a crawler). Each states its gap, `tolerance` and `hold`; reward `progress` is how much the gap closed. A reduced model is a stand-in for the full simulator: check a trained policy against the full run before claiming it.

## Practice from public guides
Read from the guides named in `SOURCES.md` and written in our own words; not yet confirmed by a run here.

- Loop place: write source (env), judge (the reward-debug table), add complexity (randomisation ranges after the task is solved).
- Does not transfer: Isaac Lab defaults and rl_games settings (licence-gated simulator).
- Teaches: SB3 2.8 needs Python 3.10+ and PyTorch 2.3+. Run `check_env()` before any training. Image observations are uint8 in 0 to 255. Custom envs subclass `gymnasium.Env`.
- Loop place: write source, then render (train).
- Teaches: use `make_vec` with sync or async mode; rewards, terminations and truncations are arrays of length num_envs; read `metadata["autoreset_mode"]` before writing bootstrap logic; close async envs. Episode statistics and video recording come from wrappers, not hand counters.
- Loop place: write source, judge.

## Not available yet
No operation exists yet for these, which the text marks (not built): a reinforcement-learning training operation for
PPO or SAC over thousands of worlds. Where a step names one, take the route it gives for today, or say the step cannot
be done yet.

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.
