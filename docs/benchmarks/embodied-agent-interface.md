---
name: embodied-agent-interface
title: Embodied Agent Interface (EAI)
description: 438 symbolic tasks (BEHAVIOR 100, VirtualHome 338) scoring language models on goal interpretation, subgoal decomposition, action sequencing and transition modelling.
aliases: LLM decision-making modules, embodied agent interface
systems: bimanual-and-mobile-manipulator
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, mapping-localisation-and-navigation
licence: MIT (code); none needed for the symbolic runs (assets); MIT (annotations) (data)
---
# Embodied Agent Interface (EAI)

## What it measures

438 symbolic tasks (BEHAVIOR 100, VirtualHome 338) scoring language models on goal interpretation, subgoal decomposition, action sequencing and transition modelling.

- **Tasks:** 438 tasks (BEHAVIOR 100, VirtualHome 338) x 4 modules
- **Success check:** LTL goal formulas and state goals checked by symbolic simulators; PDDL planner run for transition modelling: src/virtualhome_eval/resources/task_state_LTL_formula_accurate.json, src/behavior_eval/evaluation/transition_modeling/resources/behavior_new.pddl
- **Observations:** text: object list, initial state, goal
- **Actions:** LTL goals, subgoal sequences, action sequences, PDDL operators
- **Language instructions:** yes
- **Demonstrations:** gold action sequences per task

## Environment

- **Engine:** symbolic: BEHAVIOR (iGibson) and VirtualHome EvolvingGraph
- **Scenes:** symbolic
- **Objects:** inherited
- **Robots:** abstract agent
- **Definition files:** JSON task files with BDDL/LTL goals, gold action sequences and PDDL domain; evaluators per module (goal interpretation, subgoal decomposition, action sequencing, transition modelling)
- **Assets come from:** inherited

- `src/behavior_eval/evaluation/transition_modeling/resources/behavior_new.pddl`, `problem_pddl.json`, `gold_actions.json`; `src/virtualhome_eval/resources/task_state_LTL_formula_accurate.json`.

Code and annotations MIT.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **native files**.

See the plan of its host suite. Native files: tasks are JSON with LTL or BDDL goals over a symbolic state, derivable from any produced home.

## Checks

Reproduce the suite's own oracle or shortest-path baseline on 100 produced episodes and require the published oracle score within sampling error.

## Sources

- Code: https://github.com/embodied-agent-interface/embodied-agent-interface
- Paper: https://arxiv.org/abs/2410.07166
- Licence of code: MIT
- Licence of assets: none needed for the symbolic runs
- Licence of data: MIT (annotations)
- Files read: `src/behavior_eval/evaluation/transition_modeling/resources/behavior_new.pddl`; `src/virtualhome_eval/resources/task_state_LTL_formula_accurate.json`

## Not available yet

- Symbolic home exporters: VirtualHome environment graph JSON and TextWorld PDDL game files (format exporter, S; VirtualHome EvolvingGraph (MIT); TextWorld (MIT))
- Goal language compiled to a verifier: BDDL/PDDL with quantifiers, temporal order and dependencies (task language, S; bddl (MIT); unified-planning (Apache-2.0))

What it needs, in one line: room-scale scenes, navmesh and fast rendering; object-state logic

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
