# State ordered priorities and measurable budgets in a build prompt

Method · `method:state-ordered-priorities-and-measurable-budgets-in-a-build-prompt`

Write a one-shot build prompt with priorities ranked for conflicts, hard constraints, an exact target machine and numeric budgets (frame time, size) checked by a scripted run.

- Also called: ordered priorities, spec prompt

## When to use

Asking a model to build a real-time scene or app in one go.

## Decide

Rank priorities explicitly so the model knows what to sacrifice.

## Inputs

Scene description, constraints, target hardware, budgets.

## Method

List priorities in order; state constraints (no engines, procedural only, single file, zero per-frame allocations); give target spec and budgets; describe scene; require size report and scripted fly-through.

## Expected artifact

Single self-contained page meeting budgets.

## Check

Scripted 60 s run: average and worst frame time within budget; file size reported.

## Failure clue

Model trades the top priority for a lower one; budgets unmeasured.

## Provenance

noniv/abyssal-garden prompt.txt

## Links

- alternative to [Single-file Three.js scene prompt](../verifier/single-file-threejs-scene-prompt.md) (`verifier:single-file-threejs-scene-prompt`): adds ranked priorities and measurable frame-time budgets
- part of [abyssal-garden](../repo/noniv--abyssal-garden.md) (`repo:noniv/abyssal-garden`)
