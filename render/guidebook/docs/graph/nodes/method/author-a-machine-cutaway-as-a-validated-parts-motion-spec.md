# Explain a machine as a validated parts, motion and tour specification

Method · `method:author-a-machine-cutaway-as-a-validated-parts-motion-spec`

To explain a mechanism, the model writes one JSON spec of real parts, moving joints, effects, flows, section cut, exploded view and tour; a server validates it before publishing an interactive cutaway.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/integrations/clawhub/three-ws/skills/anatomy/SKILL.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: exploded view, mechanism explainer
- 'exploded view' also names, in rank order: `skill:render-box-product-ad`, `skill:render-box-exploded-view-assembly-film`, `repo:elvarofficial/teardown`, `method:build-a-coded-cutaway-from-one-reference-with-a-graded-still-loop`, `style:isometric-and-miniature/exploded-and-cutaway-view`, `paper:bang-generative-exploded-dynamics`
- 'mechanism explainer' also names, in rank order: `method:build-an-interactive-mechanism-explainer-from-one-mechanism-file`, `method:explain-a-mechanism-from-one-shared-state-model`, `repo:wixette/leibniz-stepped-reckoner`

## When to use

Someone asks how an engine, turbine, pump or other mechanism works and wants to see it.

## Decide

Model the named real machine with its real stage counts and numbers; if vague, pick the most iconic real example and say which.

## Inputs

Machine name or description; the spec reference.

## Method

Read the spec format; write parts, shapes, motion, effects, flows and tour steps; submit; fix every validation error; share the permalink.

## Expected artifact

An interactive isometric cutaway page with moving parts, x-ray, explode and tour.

## Check

Server validation passes; tour steps reference real parts; motion directions match the physics.

## Failure clue

Validator rejections naming a field; parts that do not move where the real machine moves.

## Provenance

https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/integrations/clawhub/three-ws/skills/anatomy/SKILL.md

## Links

- alternative to [Build a coded cutaway from one reference with a graded still loop](build-a-coded-cutaway-from-one-reference-with-a-graded-still-loop.md) (`method:build-a-coded-cutaway-from-one-reference-with-a-graded-still-loop`): both explain machines in 3D; this one validates a declarative spec on a server instead of hand-coding from a picture
- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:author-a-machine-cutaway-as-a-validated-parts-motion-spec provenance names 'nirholas three ws'
