# Separate source facts, inferences and invented design

Method · `method:separate-source-facts-inferences-and-invented-design`

In any creative agent step, keep stated facts, conservative inferences and new design apart, and anchor continuations on the last delivered state.

- Source: https://github.com/saturndec/waoowaoo/blob/dfec20e32298ed675050329e4a41477024148399/src/lib/creative-skills/skills/creative-core/SKILL.md
- First published 2026-01-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/waooAI/waoowaoo)
- Also called: continuation state, creative core, fact boundary

## When to use

An agent writes or continues creative work from user input.

## Decide

User-locked facts win over genre habits; make minimal reversible assumptions and say so; never invent production steps that did not happen.

## Inputs

User input, prior delivered script and its exit state.

## Method

Before writing, read the source text and the last delivery's exit state (costume, injuries, props); label additions as design; shortest sufficient path to the deliverable.

## Expected artifact

Output whose facts trace to inputs and whose additions are declared.

## Check

Spot-check named facts against the source; continuation matches previous exit state.

## Failure clue

Continuity breaks from re-imagining state from summaries.

## Provenance

saturndec/waoowaoo creative-skills/creative-core/SKILL.md

## Links

- part of [waoowaoo](../repo/saturndec--waoowaoo.md) (`repo:saturndec/waoowaoo`): method:separate-source-facts-inferences-and-invented-design provenance names 'saturndec waoowaoo'
