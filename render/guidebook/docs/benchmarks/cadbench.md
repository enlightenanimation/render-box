---
name: cadbench
title: CADBench (BlenderLLM)
description: About 700 instructions (500 simulated, 200 from forums) asking for a Blender script that builds an object; each has graded criteria on attributes, spatial relations and instruction following, judged by a vision-language model on renders.
aliases: cadbench, text to CAD script
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: Apache-2.0 (code); generated (assets); dataset on HF (data)
---
# CADBench (BlenderLLM)

## What it measures

About 700 instructions (500 simulated, 200 from forums) asking for a Blender script that builds an object; each has graded criteria on attributes, spatial relations and instruction following, judged by a vision-language model on renders.

- **Tasks:** 700
- **Success check:** VLM-scored criteria on rendered views (attribute, spatial, instruction)
- **Observations:** text instruction
- **Actions:** Blender python
- **Language instructions:** yes
- **Demonstrations:** BlendNet 12k

## Environment

- **Engine:** Blender (bpy scripts)
- **Definition files:** HF dataset FreedomIntelligence/CADBench json (instruction + criteria)
- **Assets come from:** generated

A Hugging Face dataset of instruction and criteria records; the repository holds inference and the judging prompt.

Dataset and code open (MIT repository).

## Build it in Render Box

Verdict: **today**. today.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(native files). Directly: run the script in a Blender session, `blender.preview` the views, and score. This is the kind of task Render Box exists for.

## Checks

Score a reference model's scripts with both judges and compare rank order.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/FreedomIntelligence/BlenderLLM
- Paper: arxiv:2412.14203
- Licence of code: Apache-2.0
- Licence of assets: generated
- Licence of data: dataset on HF
- Files read: `README`; `LICENSE`

## Not available yet

- The verifier is a vision-language judge over renders, which no operation provides (verifier, effort S; an open VLM in sandbox.run, or measure.text_match as a weaker stand-in).

What it needs, in one line: The verifier is a vision-language judge over renders, which no operation provides

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
28. Agent-facing generation loop as a skill: an LLM writes the package from a task sentence, checked by lint, stability, ... (operation, effort M)
