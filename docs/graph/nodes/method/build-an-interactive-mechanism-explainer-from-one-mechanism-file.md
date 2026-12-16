# Build an interactive mechanism explainer from one mechanism file

Method · `method:build-an-interactive-mechanism-explainer-from-one-mechanism-file`

A reusable kit renders ink-outlined three.js parts on drafting paper with numbered balloons and a steppable cycle; the author writes only one file of geometry, kinematics and labels, then records a frame-exact walkthrough clip.

- Source: https://github.com/moh4696/inkworks-skill/blob/8769b7d4191088a94448294d7bd28ae84d34906c/skills/inkworks/SKILL.md
- First published 2026-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/Moh4696/inkworks-skill)
- Also called: engineering drawing 3d, how it works page, mechanism explainer
- 'mechanism explainer' also names, in rank order: `method:author-a-machine-cutaway-as-a-validated-parts-motion-spec`, `method:explain-a-mechanism-from-one-shared-state-model`, `repo:wixette/leibniz-stepped-reckoner`

## When to use

Explain how a machine works as an interactive 3D page or a short clip.

## Decide

Separate kit, page shell and per-machine file; prove the split with a second machine.

## Inputs

Mechanism parts, cycle kinematics, labels, layout choice (full sheet or figure card).

## Method

1) Scaffold a mechanism file from the starter. 2) Define parts, motion per phase and balloon labels. 3) Run the smoke test at desktop and phone sizes. 4) Record a 60 fps walkthrough from a plan file; optionally add synthesised sound.

## Expected artifact

Explainer page and walkthrough MP4.

## Check

Smoke test passes in all layouts and viewports with no page errors.

## Failure clue

Kinematics drift from labels; page errors at small viewports.

## Provenance

https://github.com/Moh4696/inkworks-skill/blob/8769b7d4191088a94448294d7bd28ae84d34906c/skills/inkworks/SKILL.md

## Links

- part of [Inkworks](../repo/moh4696--inkworks-skill.md) (`repo:moh4696/inkworks-skill`): method:build-an-interactive-mechanism-explainer-from-one-mechanism-file provenance names 'moh4696 inkworks skill'
- uses [three](../tool/three.md) (`tool:three`): method:build-an-interactive-mechanism-explainer-from-one-mechanism-file summary names 'three'
