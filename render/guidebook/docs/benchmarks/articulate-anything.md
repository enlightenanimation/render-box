---
name: articulate-anything
title: Articulate-Anything
description: A vision-language model turns text, an image or a video into an articulated object as URDF.
aliases: VLM writes articulated URDF, articulate anything
systems: rigid-bodies-and-contact, articulated-objects-and-furniture
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: none stated (code); PartNet-Mobility meshes retrieved (research terms) (assets); none stated (data)
---
# Articulate-Anything

## What it measures

A vision-language model turns text, an image or a video into an articulated object as URDF. Raises success on PartNet-Mobility from 8.7 to 12.2% for prior work to 75%, by the paper. 234 stars, no licence file, ICLR 2025.

- **Success check:** a critic model rates rendered articulation against the input video; success is joint type, axis and origin within thresholds on PartNet-Mobility
- **Observations:** text, image or video in
- **Actions:** none
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** SAPIEN for checking; URDF out
- **Definition files:** model-written Python against a small URDF-building API (articulate_anything/api/odio_urdf.py), compiled to URDF; actor and critic per stage
- **Assets come from:** scanned set

Three stages, each an actor that writes and a critic that looks. Mesh retrieval (`agent/actor/mesh_retrieval/`): pick a PartNet-Mobility object and its part meshes, or plan a box layout from text. Link placement (`link_placement.py`): the model writes Python placing each part against its parent. Joint prediction (`joint_actor.py`): the model writes joint type, axis, origin and limits. All code targets a small Python API (`articulate_anything/api/odio_urdf.py`) compiled to URDF. The critic (`agent/critic/joint_prediction/joint_critic.py`) compares a rendered video of the moving joint with the input and returns a score and a reason; the actor retries. Success means joint type, axis and origin within thresholds of ground truth.

PartNet-Mobility part meshes (research terms); it retrieves, it does not make geometry.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Native files* (URDF and MJCF). (1) Parts from `cad.build` or Blender. (2) The model writes link placement and joints as MJCF. (3) `physics.control` sweeps each joint; frames go to the model beside the source video. (4) `physics.run` checks limits and penetration over the sweep. (5) `measure.mesh_match` scores the closed shape against a reference.

Render Box can already do the hard part better: it makes the part geometry, where this system can only retrieve it. It lacks the joint critic and the URDF.

### As a task an agent is given

**Asked.** From `visible/input.*` (a sentence, an image or a clip of the object moving), write the articulated model.

**Package.** `env/objects/<name>.xml` (links, joints, ranges) and its `objects.json` row.

**Verifier.** Against the hidden reference: joint type equal; axis within 0.25 rad; origin within 5 cm; range overlap; plus a sweep with frames for the agent's own critic step.  # unverified: thresholds are from memory of the paper

**Calls today.** `cad.build`, `mesh.collision`, `physics.batch` (sweep), `physics.run` (frames).

**Their prompt or guide.** `vlongle/articulate-anything` `articulate_anything/agent/actor` and `critic` (listed, not read).

## Checks

On 100 objects from Infinigen-Articulated with known joints, count joints recovered within the paper's thresholds; target the paper's 75%.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite.** Articulate-Anything cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/vlongle/articulate-anything
- Paper: https://arxiv.org/abs/2410.13882
- Licence of code: none stated
- Licence of assets: PartNet-Mobility meshes retrieved (research terms)
- Licence of data: none stated
- Files read: `articulate_anything/api/odio_urdf.py (tree)`; `articulate_anything/agent/critic/joint_prediction/joint_critic.py (tree)`; `arXiv abstract`

## Not available yet

- No articulated-object maker operation with joint checks.
- No URDF writer.
- No measure for joint axis and origin error against a reference.
- PartNet-Mobility cannot be shipped.

What it needs, in one line: Articulated-object maker: parts to joints, limits and MJCF or URDF, with a joint sweep and axis-error check; MJCF to URDF and USD writer with convex pieces, for SAPIEN, PyBullet and Isaac loaders

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
21. ManiSkill exporter: generated BaseEnv (_load_scene, _initialize_episode, evaluate) with register_env from the package (exporter, effort M)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
