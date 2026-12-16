# Refine an agent harness by propose, probe, compose

Method · `method:refine-an-agent-harness-by-propose-probe-compose`

Improve the prompts, tools and skills around a fixed model per task: propose harness edits, run them as probes on the same task, compose a final harness from behaviour contrasts without ground-truth scores, and keep lessons in a persistent improvement harness.

- Source: https://github.com/google-research/harness2/blob/6868817518876de8fd170c6a8354daca273b6191/README.md
- First published 2026-10-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/google-research/harness2)
- Also called: harness optimisation, harness2, recursive harnessing
- 'harness optimisation' also names, in rank order: `paper:meta-harness`
- 'harness2' also names, in rank order: `repo:google-research/harness2`

## When to use

Tasks in an open world are unlike those the harness was designed for and no grader is available.

## Decide

Compare trajectories, never scores; keep rubrics and answers out of authoring prompts; candidates are anonymous so an unmodified harness can win.

## Inputs

Task, base harness, model.

## Method

Run the base harness; an editor proposes invariant and domain edits; probe each; a composer reads trajectories and builds the final harness; a selector picks among anonymous outputs; a reflector writes lessons back.

## Expected artifact

Adapted harness and output per task plus updated lessons.

## Check

Benchmark scores rise against the unmodified harness on held-out tasks.

## Failure clue

Authoring prompts leak the rubric and the method overfits the grader.

## Provenance

https://github.com/google-research/harness2/blob/6868817518876de8fd170c6a8354daca273b6191/README.md; https://github.com/google-research/harness2/blob/6868817518876de8fd170c6a8354daca273b6191/harness2/core/prompts.py

## Links

- alternative to [Evolve agent skills under constraint gates](evolve-agent-skills-under-constraint-gates.md) (`method:evolve-agent-skills-under-constraint-gates`): both evolve harness parts; this one works per task without a score
- part of [harness2](../repo/google-research--harness2.md) (`repo:google-research/harness2`): method:refine-an-agent-harness-by-propose-probe-compose provenance names 'google research harness2'
