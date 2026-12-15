# Tasks where the agent writes the environment

Seventeen task cards, one for each major system in which a model writes the environment, the reward, the object or the robot program. Each says what is asked, the files of the package, what the verifier accepts, the calls that exist today, and what it waits on. Written from each system's files; nothing was run. The suite's page is `docs/benchmarks/<slug>.md`.

## Agents' Last Exam: the form Render Box exports today (`ale`)

**Asked.** The exam's own instruction; the agent writes files into its submission folder.

**Package.** `ale/task.json`, `ale/instruction.md`, `visible/**`, `hidden/**`, `solution/solve.sh`.

**Verifier.** `render ale lint` (leak check, empty submission 0, oracle 1), then the exam's engine.

**Calls today.** `world_create`, `world_export`, `render ale export`, `render ale lint`.

**Not available yet.** the exporter still writes `1.4+ale.1`; Orbit is at `schema_version = "0.2"` with `calibration/` and `validation/`.

**Their prompt or guide.** `AgentsLastExam/orbit` `packages/orbit-verify/AGENTS.md` (read) and 21 further AGENTS.md files (candidates).

## Articulate-Anything: an articulated model from text, a picture or a video (`articulate-anything`)

**Asked.** From `visible/input.*` (a sentence, an image or a clip of the object moving), write the articulated model.

**Package.** `env/objects/<name>.xml` (links, joints, ranges) and its `objects.json` row.

**Verifier.** Against the hidden reference: joint type equal; axis within 0.25 rad; origin within 5 cm; range overlap; plus a sweep with frames for the agent's own critic step.  # unverified: thresholds are from memory of the paper

**Calls today.** `cad.build`, `mesh.collision`, `physics.batch` (sweep), `physics.run` (frames).

**Not available yet.** the package check, runtime and rollouts; an axis-error measure.

**Their prompt or guide.** `vlongle/articulate-anything` `articulate_anything/agent/actor` and `critic` (listed, not read).

## CaP-X: the same task with less and less scaffolding (`cap-x`)

**Asked.** The task's instruction and a tier (S1 to S4 single turn, M1 to M4 with feedback); the tier decides which primitives exist.

**Package.** A package plus `env/primitives.json` (the primitive set a tier); the submission is `policy.py`; successful low-tier programs are compiled into a skill library.

**Verifier.** The wrapped suite's own success on hidden rows; score a tier.

**Calls today.** `physics.control`, `sandbox.run`.

**Not available yet.** the package check, runtime and rollouts (robosuite family), 8 (LIBERO).

**Their prompt or guide.** `capgym/cap-x` `scripts/skill_library_compilation/README.md` (read): parse outputs, summarise, compile the library from successful reduced-API trials.

## Code as Policies: a program over primitives (`code-as-policies`)

**Asked.** An instruction from a template (put the red block in the blue bowl); the agent writes Python that calls perception and control primitives.

**Package.** For Render Box to produce: the tabletop package, the instruction templates in `task.json`, and the primitive set as a documented module; the submission is `policy.py`.

**Verifier.** Hidden goal-state predicate on 50 hidden rows, seen and unseen templates apart.

**Calls today.** `physics.control`, `sandbox.run`.

**Not available yet.** the package check, runtime and rollouts (primitives) (not available yet).

**Their prompt or guide.** `google-research/google-research` `code_as_policies` (prompt files recalled, not fetched).

## Embodied First Exam: the robot as a service (`embodied-first-exam`)

**Asked.** `instruction.md`; the agent reaches the robot only through five MCP tools (`spec`, `observe`, `submit`, `kinematics`, `finish`) and is graded on the live episode.

**Package.** A Harbor folder: `task.toml`, `instruction.md`, `environment/docker-compose.yaml` (agent, `sim`, monitor), `environment/sim/{task.json, instance.npz}`, `environment/efe_mcp/manifest.json`, `tests/`, `solution/`. See the build list.

**Verifier.** Separate container, no network: reads `final.json`, `episode.jsonl`, `trajectory.npz`, `replay.mp4` collected from the `sim` service and re-scores the predicate on the recorded states.

**Calls today.** Scene, reset and predicate as in `examples/libero`; nothing serves the simulator.

**Not available yet.** the Harbor exporter with a simulator service (not available yet).

**Their prompt or guide.** `mll-lab-nu/embodied-first-exam` `AGENTS.md` (11.4 KB, read by heads) and one task folder read in full.

## Eureka: write the reward (`eureka`)

**Asked.** You see the environment's source and the task in one sentence, not the fitness. Write `reward.py` with `compute_reward(...) -> (total, components)`.

**Package.** `solution/reward.py` only; inputs must be attributes the environment already exposes (Eureka's own rule).

**Verifier.** Train with a fixed budget on five seeds, then score the hidden fitness (`hidden/success.json`, never shown) against `hidden/reference/` (the human reward's score). Between rounds the agent gets each component's statistics and the success rate, as Eureka's policy feedback does.

**Calls today.** None end to end: `physics.batch` holds controls fixed.

**Not available yet.** the package check, runtime and rollouts with a trainer on the GPU; the reward form of (not available yet).

**Their prompt or guide.** `eureka-research/Eureka` `eureka/utils/prompts/` (8 files; system, output tip and policy feedback read).

## GenSim: write a new tabletop task (`gensim`)

**Asked.** Propose one tabletop task that is not in `visible/task_library.json` (names, object sets and goals of the existing tasks) and write it: scene, instruction, reset range, success check and a scripted solution.

**Package.** `env/env.json`, `scene.xml`, `objects.json`, `robot.json`, `task.json`, `reset.json`, `observe.json`, `hidden/success.json` (written by the agent here, then moved out of its reach), `solution/policy.py` over the primitive `pick_place(obj, pose)`.

**Verifier.** Schema check; 50 reset draws with no penetration; success false on all 50 starts; the scripted solution reaches success on at least 45 of 50 (GenSim accepts on syntax, run and oracle completion); novelty: object set and predicate differ from every library entry.

**Calls today.** `world_create`, `physics.run` (stability, penetration), `sandbox.run` (reset draws, oracle scored by the generated verifier), `world_export`.

**Not available yet.** the package check, runtime and rollouts; a pick-and-place primitive.

**Their prompt or guide.** `liruiw/GenSim` `prompts/` (12 prompt folders: bottom-up, top-down, vanilla, fine-tune; listed) and `cliport/tasks/README.md` (read).

## GenSim2: an articulated task and the constraints that solve it (`gensim2`)

**Asked.** For the given articulated object, write a task (open, close, turn, press) and the keypoint constraints of each sub-goal, so that a solver can plan it.

**Package.** `env/env.json`, `scene.xml`, `objects.json`, `robot.json`, `task.json`, `reset.json`, `observe.json`, `solution/constraints.json` (a list of sub-goals; each names tool and object keypoints as sites, axis constraints and the joint target), `hidden/success.json` on the joint.

**Verifier.** The solver (inverse kinematics on the constraints) drives the joint past `objects.json`'s threshold on 50 hidden starts; execution rate and solution rate reported apart, as GenSim2 does; four frames returned for the model to look at.

**Calls today.** `physics.run`, `physics.control` (step the plan), `sandbox.run` with mink for the solver.

**Not available yet.** the package check, runtime and rollouts (articulated objects), 3, 4.

**Their prompt or guide.** `GenSim2/GenSim2` `gensim2/env/solver/README.md` (candidate, not read); its prompt folder was not found at the guessed path.

## Gym-Anything for Robotics: a whole simulation of a job (`gym-anything-robotics`)

**Asked.** Read the action group (a job, its actions and what they need). Research it, design the simulation, build it with its tasks and checks, and write the evidence report.

**Package.** `research.md`, the full `env/`, one `task.json` and `hidden/success.json` a task, `REPORT.md` (each parameter with its source, validation experiments with stated tolerance, limits).

**Verifier.** Four audits, as theirs: qualitative (physics, realism, grounded parameters), evidence (each interaction shown), infrastructure (speed, complete interface), hack (legal actions that break it). Ours makes three of them numbers: `physics.run` measures, every mass and friction in `objects.json` cites a source, and a fuzz of legal actions that must not explode.

**Calls today.** `world_create`, `physics.run`, `physics.fit`, `physics.batch`, `sandbox.run`, world forks for each audit round.

**Not available yet.** the package check, runtime and rollouts; an engine for liquids, cloth and soil coupled to a robot (rigid jobs only until then).

**Their prompt or guide.** `gym-anything/robotics` `creation_audit/README.md` and `agents/README.md` (both read): three creator turns (research, build, blind nudge) and seven prompt files under `memory/`.

## Holodeck: a house from one sentence (`holodeck-generator`)

**Asked.** Build the home described in `visible/request.txt`: rooms, doors, windows, objects, and the relations between them.

**Package.** `env/layout.json` (rooms as polygons, openings, objects with relations: against wall, near, facing, on top of, aligned), the solved `scene.xml`, `objects.json` with how each object was made.

**Verifier.** Share of relations satisfied; no penetration; every room reachable through a door on a floor grid; each object moves under 2 cm in a drop test; the hidden checklist of room types and object categories from the request.  # unverified: the 2 cm figure is ours

**Calls today.** `cad.build` or Blender for objects, `mesh.collision`, `physics.run` (drop test), `sandbox.run` (relation and reach checks).

**Not available yet.** a layout solver; the build list (not available yet).

**Their prompt or guide.** `allenai/Holodeck` `ai2holodeck/generation/prompts.py` (19.9 KB, read by heads: floor plan, wall height, doorway, window, object selection, constraints).

## Infinigen and Infinigen-Articulated: write a generator, not an object (`infinigen`)

**Asked.** Write a procedural generator for the category in `visible/category.json` (parts, joints, size ranges): a seed in, an articulated object out.

**Package.** `gen/<category>.py` (parameters and a `build(seed)` that writes MJCF and meshes), 20 sampled seeds under `env/objects/`, an `objects.json` row a seed.

**Verifier.** Every seed loads; each joint sweeps its whole range with no self-penetration; sizes inside the hidden range; collision hulls closed; 20 seeds differ (pairwise shape distance above a floor).

**Calls today.** `cad.build` (parts), `mesh.collision`, `physics.batch` (sweeps), `sandbox.run`.

**Not available yet.** the package check, runtime and rollouts.

**Their prompt or guide.** `princeton-vl/infinigen` (no agent prompts: people wrote the generators; its docs are the reference for (not available yet)).

## PartNet-Mobility: an open set in its place (`partnet-mobility`)

**Asked.** For each category in `visible/categories.json`, make k articulated instances a robot can use, with no file carried from the original (research-only licence).

**Package.** As the Infinigen card, a category a folder; `objects.json` records `made: cad.build | blender` and the run.

**Verifier.** As the Infinigen card, plus coverage: every category present, joint types match the category's hidden table.

**Calls today.** As the Infinigen card.

**Not available yet.** the package check, runtime and rollouts. Carrying the original is blocked by licence.

**Their prompt or guide.** none (a dataset).

## RLE-Bench: the agent as robot learning engineer (`rle-bench`)

**Asked.** One of nine families, for example: write the training pipeline for a humanoid motion-tracking policy (one GPU, four hours); the checkpoint is scored in another simulator under hidden randomisation.

**Package.** A Harbor template a family: `task.toml`, `instruction.md`, `harness/` (simulator code and MJCF), `tests/score_task.py`; the submission is a checkpoint, a design or a controller.

**Verifier.** The family's scorer on hidden seeds; a golden submission must get its reference score and a null one 0.

**Calls today.** MJCF and reset files; `physics.batch` for open-loop checks.

**Not available yet.** the package check, runtime and rollouts with a trainer; the Harbor exporter; a second engine pin for the cross-simulator check.

**Their prompt or guide.** `RLE-Bench/RLE-Bench` (its AGENTS.md is a 14-byte pointer; `sim/libero/README.md`, `sim/perception/README.md` candidates).

## RoboARCade: the model is the policy (`roboarcade`)

**Asked.** A long-horizon manipulation instruction; the agent acts step by step through a text or a visual interface.

**Package.** By the abstract, one data pack a task (scene, robot, reset range, check) on MuJoCo: the package of the skill section 3 as it stands.

**Verifier.** The pack's check on hidden rows, with widened start ranges as the harder split.

**Calls today.** `physics.control` sessions already give step, observation and frames.

**Not available yet.** the package check, runtime and rollouts. No repository found, so nothing is confirmed.

**Their prompt or guide.** none found.

## RoboGen: propose, build and decompose a task (`robogen`)

**Asked.** Given one articulated object, propose a task a robot could learn on it, build the scene with the objects the task needs at real sizes, split the task into substeps, and for each substep write either a predicate (a primitive can do it) or reward terms (it must be learned).

**Package.** `env/env.json`, `scene.xml`, `objects.json`, `robot.json`, `task.json`, `reset.json`, `observe.json`; `task.json.substeps[]` each `{text, kind: primitive | reward, predicate | reward}`; every object size in metres in `objects.json`.

**Verifier.** RoboGen has no success check; ours adds one: sizes inside a hidden range by category; no penetration at reset; each substep predicate false at its start and reachable (joint sweep or oracle); the final predicate true only after the last substep.

**Calls today.** `cad.build`, `mesh.collision`, `physics.run`, `physics.batch` (joint sweeps), `sandbox.run`.

**Not available yet.** the package check, runtime and rollouts (not available yet) and a trainer for the reward substeps.

**Their prompt or guide.** `Genesis-Embodied-AI/RoboGen` `gpt_4/prompts/` (9 prompt files; `prompt_manipulation.py` read by heads).

## RoboTwin 2.0: write the expert program for a fixed task (`robotwin-generator`)

**Asked.** The environment and the instruction are given. Write `solution/policy.py` with the dual-arm primitive set (choose an arm, grasp an actor at a functional point, place at a pose, move by a displacement).

**Package.** `solution/policy.py` only; the environment is visible and fixed; functional points are named sites listed in `objects.json`.

**Verifier.** Hidden `success.json` on 50 hidden rows of `episodes.npz`; pass rate reported; on failure the frames of the failed step go back to the agent (RoboTwin's observation agent), never the predicate.

**Calls today.** `physics.control` sessions for one rollout; `sandbox.run` for the verifier.

**Not available yet.** the package check, runtime and rollouts (a primitive layer with functional points) (not available yet).

**Their prompt or guide.** `RoboTwin-Platform/RoboTwin` `code_gen/prompt.py` (16.5 KB, read by heads: arm tags, functional points, place on top).

## RobotWorld: 84 robot-use tasks behind one tool interface (`robotworld`)

**Asked.** `instruction.md` and a step budget; the simulation pauses while the agent thinks; actions go through an MCP bridge.

**Package.** A Harbor folder with a `simulator` compose service, `robotworld-task.json`, `tests/grade.py` and `tests/task.json`.

**Verifier.** `grade.py` on the finalised episode; a reference replay must get the same score on the original and on ours.

**Calls today.** As the Embodied First Exam card.

**Not available yet.** the Harbor exporter with a simulator service (not available yet).

**Their prompt or guide.** `robotworldai/robotworld` (249 README candidates under `docs/native17/handoff/sources/`, not pulled).
