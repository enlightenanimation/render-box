# Adapt a motion design package while keeping its timing

Method · `method:adapt-a-motion-design-package-preserving-timing`

Reuse a packaged motion design (a MOTION/DESIGN spec, sequence, presets and input schema) by swapping copy and assets inside the declared input limits while timing and movement stay fixed.

- Source: https://github.com/nexu-io/opengame/blob/9c3754a931cd9733df3e8177aed914b1a8eb9301/packages/motion-package/examples/product-story/SKILL.md
- Licence: Apache-2.0
- First published 2026-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/opengame)
- Also called: MOTION.md, design remix, motion package, motion preset
- 'motion md' also names, in rank order: `method:package-a-motion-recipe-with-manifest-schema-and-deterministic-shot-plan`, `method:recreate-a-reference-video-as-an-editable-motion-project-from-a-timed-decision-table`
- 'motion package' also names, in rank order: `method:package-a-motion-recipe-with-manifest-schema-and-deterministic-shot-plan`

## When to use

A user picks an existing motion example and wants it with their own product, lesson or title.

## Decide

Change only declared inputs (copy, logo, images, accent); refuse inputs that break the package limits rather than retiming scenes.

## Inputs

Motion package folder (spec, sequence.json, presets, inputs schema), the user's copy and assets.

## Method

Read the package's motion spec for the scene rhythm and limits; validate the user's inputs against the input schema (lengths, counts); pick a preset; substitute copy and assets; keep every scene start, duration and easing; render and compare side by side with the original.

## Expected artifact

The same film structure carrying the user's content, plus the comparison render.

## Check

Scene boundaries and key poses land at the same times as the original; text fits inside the declared limits.

## Failure clue

Long copy forcing shrunken type or retimed beats; preset values edited by hand instead of chosen.

## Provenance

nexu-io/opengame library/skills/openmotion-design-remix, packages/motion-package/examples/product-story

## Links

- part of [opengame](../repo/nexu-io--opengame.md) (`repo:nexu-io/opengame`): method:adapt-a-motion-design-package-preserving-timing provenance names 'nexu io opengame'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
