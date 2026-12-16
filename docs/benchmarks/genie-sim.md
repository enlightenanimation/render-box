---
name: genie-sim
title: Genie Sim (AgiBot)
description: AgiBot's open simulation and evaluation platform for its G1 and G2 humanoids (2025 to 2026; 1,936 stars, pushed 11 Dec 2026): 200+ tasks, 5,000+ assets, 10,000+ hours of synthetic data, with language-model task generation and vision-model s
aliases: genie sim, sim eval for AgiBot G1
systems: fixed-base-arm-and-gripper, humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MPL-2.0 style (see repo) (code); 5,000+ assets on HF/ModelScope, CC BY-NC-SA (assets); AgiBot World, CC BY-NC-SA (data)
---
# Genie Sim (AgiBot)

## What it measures

AgiBot's open simulation and evaluation platform for its G1 and G2 humanoids (2025 to 2026; 1,936 stars, pushed 11 Dec 2026): 200+ tasks, 5,000+ assets, 10,000+ hours of synthetic data, with language-model task generation and vision-model scoring. Isaac Sim, which is licence-gated; assets and data CC BY-NC-SA.

- **Tasks:** 200
- **Success check:** LLM-generated checkers + VLM scoring
- **Observations:** RGB-D
- **Actions:** joint
- **Language instructions:** yes
- **Demonstrations:** 10K+ hours synthetic

## Environment

- **Engine:** Isaac Sim (licence-gated)
- **Scenes:** many
- **Objects:** 5,000+
- **Robots:** AgiBot G1/G2
- **Definition files:** LLM task generation (source/data_collection/client/layout/task_generate.py) over USD scenes
- **Assets come from:** generated + scanned

USD scenes and assets from Hugging Face or ModelScope; task and layout generation in `source/data_collection/client/layout/task_generate.py`; language-model task scripts in `source/data_collection/scripts/collect_llm_task.py`.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine for native files; equivalent tasks with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*. The same idea, a model writes the layout and the checker, is Render Box's own; the scenes are rebuilt as MJCF with made assets.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/genie-sim/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

No shared engine: scripted expert success on ten rebuilt tasks, and human agreement with the checker on 50 clips.

## Sources

- Code: https://github.com/AgibotTech/genie_sim
- Paper: arxiv.org/abs/2601.02078
- Licence of code: MPL-2.0 style (see repo)
- Licence of assets: 5,000+ assets on HF/ModelScope, CC BY-NC-SA
- Licence of data: AgiBot World, CC BY-NC-SA
- Files read: `source/data_collection/client/layout/task_generate.py`; `source/data_collection/scripts/collect_llm_task.py`

## Not available yet

- Isaac Sim is not run; USD with physics schema is not written.
- AgiBot robot models in MJCF.
- Non-commercial assets cannot be reused; equivalents must be made.

What it needs, in one line: equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
