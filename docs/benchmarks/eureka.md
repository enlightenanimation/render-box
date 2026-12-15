---
name: eureka
title: Eureka
description: A language model writes reward functions and improves them by evolutionary search, with reinforcement learning in the loop.
aliases: LLM reward design
systems: rigid-bodies-and-contact, dexterous-hand, humanoid, quadruped-and-legged-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: MIT (code); IsaacGymEnvs and Bi-DexHands assets under their own licences (assets); MIT (data)
---
# Eureka

## What it measures

A language model writes reward functions and improves them by evolutionary search, with reinforcement learning in the loop. 29 Isaac Gym environments over 10 robot morphologies; beats the human-written reward on 83% of tasks with a 52% average normalised gain, by the abstract. 3,222 stars, MIT, ICLR 2024.

- **Tasks:** 29
- **Success check:** a task fitness function F already in each environment (success rate or task score); the model never sees it
- **Observations:** state vectors
- **Actions:** joint targets
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** Isaac Gym
- **Scenes:** 29
- **Robots:** 10 morphologies: Shadow Hand, Allegro, Franka, ANYmal, humanoid, quadcopter and others
- **Definition files:** the environment source with its reward stripped (eureka/envs/isaac/<task>_obs.py) is the prompt; the model returns compute_reward() as TorchScript
- **Assets come from:** hand-made

The environment already exists. The prompt is its source with the reward removed (`eureka/envs/isaac/<task>_obs.py`), a task sentence, and `eureka/utils/prompts/initial_system.txt`, which asks for `compute_reward(...)` as TorchScript returning a total and a dict of components. `eureka/eureka.py` samples 16 candidates a round, patches each into the environment, trains a policy for each on GPU, then feeds back per-component statistics (`policy_feedback.txt`) or the traceback (`execution_error_feedback.txt`) for five rounds. Selection uses a hidden task fitness the model never sees.

IsaacGymEnvs and Bi-DexHands assets. Isaac Gym is licence-gated and no longer developed.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks* on MuJoCo. (1) The 29 environments' MuJoCo counterparts as MJCF (most exist in open suites). (2) The model writes a reward over named observations. (3) `physics.batch` on MuJoCo Warp steps thousands of rows. (4) A trainer consumes them. (5) `physics.measure` computes the hidden fitness.

Eureka needs only two things from a harness: fast batched training and a hidden fitness. Render Box has the second and half of the first. Until a trainer exists, the environments are in reach and the loop is not.

### As a task an agent is given

**Asked.** You see the environment's source and the task in one sentence, not the fitness. Write `reward.py` with `compute_reward(...) -> (total, components)`.

**Package.** `solution/reward.py` only; inputs must be attributes the environment already exposes (Eureka's own rule).

**Verifier.** Train with a fixed budget on five seeds, then score the hidden fitness (`hidden/success.json`, never shown) against `hidden/reference/` (the human reward's score). Between rounds the agent gets each component's statistics and the success rate, as Eureka's policy feedback does.

**Calls today.** None end to end: `physics.batch` holds controls fixed.

**Their prompt or guide.** `eureka-research/Eureka` `eureka/utils/prompts/` (8 files; system, output tip and policy feedback read).

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/eureka/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Run the loop on five tasks with MuJoCo counterparts (cartpole, ant, humanoid, Shadow Hand, Franka cabinet); the written reward must match or beat the human reward's fitness on three seeds.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite.** Eureka cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/eureka-research/Eureka
- Paper: https://arxiv.org/abs/2310.12931
- Licence of code: MIT
- Licence of assets: IsaacGymEnvs and Bi-DexHands assets under their own licences
- Licence of data: MIT
- Files read: `eureka/utils/prompts/initial_system.txt`; `eureka/eureka.py (tree)`; `eureka/envs/isaac/shadow_hand_obs.py (tree)`; `arXiv abstract`

## Not available yet

- No trainer and no closed-loop policy rollouts at scale: `physics.batch` holds `ctrl` fixed.
- No environment object exposing observations by name for a reward to read.
- Isaac Gym environments must be rebuilt on MuJoCo.

What it needs, in one line: Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl); GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
