---
name: render-box-imitation-learning-from-demonstrations
description: Train a policy that repeats a demonstrated skill from camera images and joint state, and measure its success rate: pick and place, insertion, bimanual transfer, opening a drawer. Use it for "train a policy from these 50 episodes", "clone this pick-and-place". Not for making the demonstrations, a task with a clear reward and no demonstrations, or fine-tuning a multi-gigabyte robot model.
---

# Imitation learning from demonstrations

Use it when demonstrations of the task exist or can be generated, and the person wants a policy that
repeats the skill from camera images and joint state: pick and place, insertion, bimanual transfer,
opening a drawer, folding. The product is a small policy checkpoint and its success rate.

Not for: making the demonstrations (`render-box-demonstration-generation`), a task with a clear reward and no
demonstrations (`render-box-reinforcement-learning-policy`), tracking one reference motion (another skill), or
fine-tuning a multi-gigabyte foundation model (recorded as too large: OpenVLA 15 GB, pi0 14 GB,
GR00T 5.5 to 6.6 GB).

## What done looks like

1. A dataset that loads: episode and frame counts match its metadata, action and state dimensions
   match the robot, statistics present.
2. A checkpoint of a policy family that passes the size screen: ACT about 0.2 GB, Diffusion Policy
   about 1 GB, SmolVLA 0.9 GB (all Apache-2.0 as LeRobot publishes them).
3. Success over 50 episodes on stored initial states for **every saved checkpoint**, 3 training seeds
   for a comparison; the reported number names its checkpoint rule (last, or best on separate seeds).
4. From 50 clean single-task episodes ACT should pass 70% on the training setup (LeRobot's own
   target); below that, the data is the first suspect.

## Define the target first

State the success predicate, the cameras (names, resolution, rate), the action space (absolute joint
targets are the common default) and the data budget. Pick the policy by data shape: single task, ACT;
several valid ways to do it, Diffusion Policy; language or many tasks, SmolVLA. Plan steps from epochs:
5 to 10 passes; steps = epochs x frames / batch. 50 episodes x 30 s x 30 fps is 45,000 frames, so
about 28,000 to 56,000 steps at batch 8. Published speed: 30k ACT steps in about 30 min on an H100;
"a few hours" for 100k on one GPU. So one G4 call (15 min) is a chunk, not a run: checkpoint and chain.

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. Get the data into one format: a dataset-conversion operation (not built) (robomimic HDF5, RLDS, Minari → LeRobot).
   Today: a `sandbox.run` script, if the reader library is supplied as an input (none is in the image).
2. Check it: counts, a contact sheet of first and last frames per episode (`image.sheet`), action
   ranges, and that replaying stored actions from the stored state reproduces the episode
   (`physics.run` with a `rows` file per episode is the nearest today; it holds one `ctrl`, so
   step-by-step replay needs `physics.control`).
3. Train: `policy.train` with `method: clone` fits a small tanh network on CPU to the observations and actions of
   `env.rollout`'s `rollouts.npz` (`record: states`), a fifth of the episodes held out. Record whole episodes on a
   package scored by reward terms, so the record shows the goal being held. It clones observation numbers only:
   camera policies, action chunks (ACT) and diffusion policies are an imitation-learning training operation (not built).
4. Evaluate: `env.rollout` with `policy: policy.json` and `weights: weights.npz` on the frozen episodes, 50 or more,
   reading `success_rate` and its Wilson 95% interval, never the training loss.
5. `physics.measure` on recorded evaluation rows for contact and limit violations.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | no reader for outside datasets (LeRobot, robomimic); `policy.train` clones observation numbers only: no cameras, action chunks or diffusion | success over 50 episodes x 3 seeds on stored initial states, interval reported |
| Bimanual and mobile manipulator | core | no reader for outside datasets (LeRobot, robomimic); `policy.train` clones observation numbers only: no cameras, action chunks or diffusion | transfer-cube and insertion success over 50 episodes x 3 seeds |
| Dexterous hand | works | no reader for outside datasets (LeRobot, robomimic); `policy.train` clones observation numbers only: no cameras, action chunks or diffusion | success over 50 episodes x 3 seeds |
| Wheeled and tracked robot | works | no reader for outside datasets (LeRobot, robomimic); `policy.train` clones observation numbers only: no cameras, action chunks or diffusion | success and path-length ratio against the planner |
| Humanoid | works | no reader for outside datasets (LeRobot, robomimic); `policy.train` clones observation numbers only: no cameras, action chunks or diffusion | tracking RMS and fall rate over the clip set |
| Road vehicle and driving | works | no reader for outside datasets (LeRobot, robomimic); `policy.train` clones observation numbers only: no cameras, action chunks or diffusion | route completion and infractions per km |
| Rigid bodies and contact | works | no reader for outside datasets (LeRobot, robomimic); `policy.train` clones observation numbers only: no cameras, action chunks or diffusion | coverage >= 0.95 counted as success over 50 episodes |
| Articulated objects and furniture | works | no reader for outside datasets (LeRobot, robomimic); `policy.train` clones observation numbers only: no cameras, action chunks or diffusion | success on held-out instances |
| Cloth, rope and thin shells | works | no reader for outside datasets (LeRobot, robomimic); `policy.train` clones observation numbers only: no cameras, action chunks or diffusion | fold IoU against target >= 0.8 |

Rare: Custom mechanism and hardware design, Quadruped and legged robot, Drone and aerial vehicle, Boat and underwater vehicle, Soft and continuum robot, Soft bodies and elastic solids, Liquids, Granular material and powders, Crowds, traffic and agents, Human body and biomechanics. No fit: Smoke, gas and aerodynamics, Fracture and destruction, Heat and diffusion, Structures under load, Molecules and particles, Waves, optics and fields, Orbits and many-body gravity.

## Add complexity in this order

State-based BC on one task → images from one fixed camera → wrist camera → more object-pose range →
more episodes aimed at the failing stage (10 to 20 at a time) → second task or language → RL
fine-tuning in simulation.

## Sub-kinds

Action-chunking transformer (ACT) · diffusion and flow policies · small vision-language-action
(SmolVLA) · state-based BC and BC-RNN (robomimic) · DAgger and teacher-student distillation
(`imitation`) · point-cloud policies (3D Diffusion Policy) · offline RL on logged data (no skill yet).

## How it is verified

Closed-loop success with an interval, never validation loss; evaluation seeds apart from any used to
choose a checkpoint; a replay check of the dataset itself; the policy file's size and its licence
recorded beside the dataset's licence.

## Benchmarks that exercise this

ALOHA sim / gym-aloha (staged reward 0 to 4 from contact pairs; success is the top stage) · Push-T
(coverage, success past 95%) · LIBERO and LIBERO-Plus, LIBERO-PRO (BDDL predicates, 50 episodes a
task) · robomimic (Lift, Can, Square, Transport, Tool Hang) · Meta-World · RoboCasa · CALVIN (length of
a 5-instruction chain) · SimplerEnv (matches real setups) · RoboTwin 2.0 · D4RL kitchen and adroit sets.

## Toolkits

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

First: LeRobot (Apache-2.0) with ACT, Diffusion, SmolVLA; robomimic (MIT) for state-based BC and the
HDF5 format; gym-aloha and gym-pusht (Apache-2.0) as acceptance tests; `imitation` (MIT) for DAgger.
Later: DPPO, 3D Diffusion Policy. Refused as too large: OpenVLA, pi0 and pi0.5 (also Gemma terms),
GR00T, MiniVLA as shipped; SmolVLA is the small open one.
- `dataset.read` reads an outside dataset (LeRobot .zip, robomimic, Minari or D4RL .hdf5) into the rollout record; image keys are named in skipped, not read.
- `policy.chunks` clones a picture-and-action-chunk policy on CPU: a small convolution encoder reads `dataset.render`'s images with the observations and predicts the next actions as a chunk, scored on held-out episodes; policy.json is the shared contract with kind conv_chunk.

## Not available yet

No operation exists yet for these, which the text marks (not built): a dataset-conversion operation; an imitation-
learning training operation for camera, chunked or diffusion policies. Where a step names one, take the route it gives for
today, or say the step cannot be done yet.

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.
