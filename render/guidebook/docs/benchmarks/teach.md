---
name: teach
title: TEACh
description: Two-agent household dialogue tasks in AI2-THOR: 3,047 human sessions, 12 task families with parameters.
aliases: dialogue-guided household tasks
systems: bimanual-and-mobile-manipulator, articulated-objects-and-furniture
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, mapping-localisation-and-navigation
licence: Apache-2.0 (LICENSE file; GitHub shows none) (code); Apache-2.0 (AI2-THOR) (assets); CDLA-Sharing-1.0 (data)
---
# TEACh

## What it measures

Two-agent household dialogue tasks in AI2-THOR: 3,047 human sessions, 12 task families with parameters.

- **Tasks:** 12
- **Success check:** task definitions as nested JSON with property checks (src/teach/meta_data_files/task_definitions/*.json) evaluated by dataset/task_THOR.py against simulator state
- **Observations:** egocentric RGB, dialogue history
- **Actions:** discrete nav and object interaction with a click point
- **Language instructions:** yes
- **Demonstrations:** 3,047 human-human dialogue sessions

## Environment

- **Engine:** Unity (AI2-THOR)
- **Scenes:** 109 iTHOR rooms
- **Objects:** as iTHOR
- **Robots:** abstract agent
- **Definition files:** game JSON (initial state, interactions, final state) + task_definitions/*.json; simulators/simulator_THOR.py
- **Assets come from:** hand-made (iTHOR)

- `src/teach/meta_data_files/task_definitions/*.json`: nested task definitions with object property checks; evaluated by `src/teach/dataset/task_THOR.py`; sessions as game JSON.

Data CDLA-Sharing-1.0.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **equivalent tasks**.

See the plan of its host suite. Equivalent tasks; the nested JSON task definitions port directly to a verifier.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/teach/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Reproduce the suite's own oracle or shortest-path baseline on 100 produced episodes and require the published oracle score within sampling error.

## Sources

- Code: https://github.com/alexa/teach
- Paper: https://arxiv.org/abs/2110.00534
- Licence of code: Apache-2.0 (LICENSE file; GitHub shows none)
- Licence of assets: Apache-2.0 (AI2-THOR)
- Licence of data: CDLA-Sharing-1.0
- Files read: `src/teach/dataset/task_THOR.py`; `src/teach/meta_data_files/task_definitions/401__basic_kitchen_tasks.json`

## Not available yet

- Object-state layer on MuJoCo: cooked, toggled, sliced, dirty, filled, temperature as tracked attributes with transition rules (engine, M; OmniGibson object_states + transition_rules (MIT) as the design to port)
- Discrete skill layer over physics (navigate-to, pick, place, open, toggle) with preconditions, as THOR and PARTNR expose (engine, M; none ready-made; mink IK in sandbox.run plus kinematic attach)
- Goal language compiled to a verifier: BDDL/PDDL with quantifiers, temporal order and dependencies (task language, S; bddl (MIT); unified-planning (Apache-2.0))

What it needs, in one line: Object-state layer on MuJoCo: cooked, toggled, sliced, dirty, filled, temperature as tracked attributes with transition rules; Discrete skill layer over physics (navigate-to, pick, place, open, toggle) with preconditions, as THOR and PARTNR expose

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
27. Household equivalent on MuJoCo, or ProcTHOR house JSON out using AI2-THOR's asset ids (exporter, effort L)
