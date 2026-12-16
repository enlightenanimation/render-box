# Grade agent-built effects from filmstrips with a second agent

Method · `method:grade-agent-built-vfx-from-filmstrips`

Build an effect from code, film it in an engine, review a filmstrip, and have a separate grader approve, with a round cap.

- Source: https://github.com/kanaworksai-hue/effekseer-vfx-skill/blob/b0eea1085f2e3e0fa0b5cc77c58c9a845f0bec96/README.es.md
- First published 2026-10-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/kanaworksai-hue/effekseer-vfx-skill)
- Also called: filmstrip review, vfx grading loop

## When to use

An agent generates a time-based visual (particle effect, animation) whose quality only shows in motion.

## Decide

Judge from a sampled filmstrip, and separate the builder from the grader.

## Inputs

Effect source (recipe), engine to film it, frame sampling plan, grading rubric.

## Method

Compile and film the effect; sample frames into a strip (op:image.sheet); the builder fixes visible faults; a second agent grades the strip without the builder's notes; stop at pass or after a fixed cap (about 8 rounds; typical 3-5).

## Expected artifact

Effect source, filmstrip per round, grader verdicts.

## Check

Grader pass on the last strip; round count under the cap.

## Failure clue

Rounds hit the cap with alternating fixes, meaning the rubric or the recipe vocabulary is wrong.

## Provenance

saved reference; saved reference; github.com/kanaworksai-hue/effekseer-vfx-skill

## Links

- part of [effekseer-vfx-skill](../repo/kanaworksai-hue--effekseer-vfx-skill.md) (`repo:kanaworksai-hue/effekseer-vfx-skill`): method:grade-agent-built-vfx-from-filmstrips provenance names 'kanaworksai hue effekseer vfx skill'
- uses [image.sheet](../op/image.sheet.md) (`op:image.sheet`): method:grade-agent-built-vfx-from-filmstrips method names image.sheet

## Linked from

- [Draft, render, look and refine a code-drawn pixel effect](draft-render-look-refine-a-code-drawn-pixel-effect.md) (`method:draft-render-look-refine-a-code-drawn-pixel-effect`) alternative to this
- [Review renders as contact sheets at timeline beats](review-renders-as-contact-sheets-at-timeline-beats.md) (`method:review-renders-as-contact-sheets-at-timeline-beats`) alternative to this
