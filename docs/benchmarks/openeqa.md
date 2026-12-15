---
name: openeqa
title: OpenEQA
description: 1,636 human questions over 180+ scanned environments, answered from an episode's frames and scored by an LLM judge.
aliases: embodied question answering
systems: bimanual-and-mobile-manipulator
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, mapping-localisation-and-navigation
licence: MIT (code); HM3D Matterport terms; ScanNet terms of use (assets); MIT (question file) (data)
---
# OpenEQA

## What it measures

1,636 human questions over 180+ scanned environments, answered from an episode's frames and scored by an LLM judge.

- **Tasks:** 1,636 questions in 7 categories
- **Success check:** LLM-Match: an LLM scores each answer 1-5 against the human answer: openeqa/evaluation/llm_match.py
- **Observations:** episode history frames (RGB, depth, pose) or active exploration
- **Actions:** text answer
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** none (recorded episodes: HM3D renders via Habitat, ScanNet video)
- **Scenes:** 180+ environments
- **Objects:** n/a
- **Robots:** none
- **Definition files:** data/open-eqa-v0.json (question, answer, category, episode_history) + frame folders
- **Assets come from:** scanned set

- `data/open-eqa-v0.json` (question, answer, category, episode_history); `openeqa/evaluation/llm_match.py`.

Needs no simulator; answers come from the builder's own object list.

## Build it in Render Box

Verdict: **today**. today

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **equivalent data**.

See the plan of its host suite. Equivalent data: render a walk through a produced home (`blender.render` or `physics.control` frames), questions and answers from the scene's ground truth.

## Checks

Reproduce the suite's own oracle or shortest-path baseline on 100 produced episodes and require the published oracle score within sampling error.

## Sources

- Code: https://github.com/facebookresearch/open-eqa
- Paper: https://open-eqa.github.io
- Licence of code: MIT
- Licence of assets: HM3D Matterport terms; ScanNet terms of use
- Licence of data: MIT (question file)
- Files read: `data/open-eqa-v0.json`; `openeqa/evaluation/llm_match.py`

## Not available yet

- Semantic annotation of produced homes: category, room, receptacle surfaces, segmentation ids (asset source, S; MuJoCo segmentation render; object ids from the builder)
- Matterport-derived scans (MP3D, HM3D) and HSSD are non-commercial: replace with own homes (licence, M; real2sim + splat.train for filmed rooms; ReplicaCAD (CC-BY-4.0); generated houses)

What it needs, in one line: Semantic annotation of produced homes: category, room, receptacle surfaces, segmentation ids; Matterport-derived scans (MP3D, HM3D) and HSSD are non-commercial: replace with own homes

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
25. Habitat exporter: scene dataset config, GLB stage and objects, navmesh, episodes.json.gz, Hydra YAML (exporter, effort L)
