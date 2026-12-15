# Measure the top of a genre frame by frame and score your cut the same way

Method · `method:measure-the-top-of-a-genre-frame-by-frame-and-score-your-cut-the-same-way`

Derive a genre's quality bar from measurements of its most-viewed examples, then measure the agent's cut with the same probes and fix the gaps.

- Source: no primary locator meeting the rule for this node type has been verified
- First published: unknown (no locator is recorded for it)
- Also called: genre corpus measurement, reference corpus bar

## When to use

Making a film in an established format (3D science shorts) whose success pattern is visible in top examples.

## Decide

Set the bar from measured numbers across many top examples, not from taste or one reference.

## Inputs

The 50 or so most-viewed examples; probes for camera motion type, transitions and cut count.

## Method

Run cut detection and camera-motion classification on each example; aggregate (for example push/pull only, few hard cuts); write the bar; render your cut; run the same probes; revise where it differs.

## Expected artifact

A measured genre bar and a cut whose measurements sit inside it.

## Check

Same probes on output vs corpus: transition types, cut counts and motion classes within the corpus range.

## Failure clue

Pans or many hard cuts where the corpus has none; bar written from one example.

## Provenance

saved reference (Claude Blender science-short skill)

## Links

- uses [blender](../tool/blender.md) (`tool:blender`): method:measure-the-top-of-a-genre-frame-by-frame-and-score-your-cut-the-same-way provenance names 'blender'
