# Animate PPTX by Morph with shape names matched across slides

Method · `method:animate-pptx-by-morph-with-shape-names-matched-across-slides`

Make continuous cross-slide motion in PowerPoint by giving the same object the same name on consecutive slides with the Morph transition, changing only position, size, rotation or colour, and parking exit objects off-slide as ghosts.

- Source: https://github.com/iofficeai/officecli/blob/95b66e3392a33ec6150cbb2a18b2efaa99cabf76/skills/morph-ppt/SKILL.md
- First published 2026-03-15 (day; repository created on GitHub) · [source](https://api.github.com/repos/iOfficeAI/OfficeCLI)
- Also called: Keynote-style animation, Morph transition, PowerPoint morph
- 'morph transition' also names, in rank order: `style:motion-graphics/shape-morph`

## When to use

A deck should move like a continuous animation rather than cut between slides.

## Decide

Name-match shapes for Morph rather than relying on automatic matching; keep a ghost copy off-canvas for entries and exits.

## Inputs

Slide plan with object states, officecli.

## Method

Plan states per slide; create the first slide's shapes with stable names; duplicate the slide, change only the properties that should animate, set the Morph transition; move objects that leave to just off the slide edge; for 3D, insert a GLB and vary camera per slide; render pages to images and check each state.

## Expected artifact

A PPTX whose slides morph smoothly.

## Check

Rendered page images per slide; names identical across the pair for every moving object.

## Failure clue

Objects fade instead of moving because names differ; ghost objects visible at the edge.

## Provenance

iofficeai/officecli skills/morph-ppt/SKILL.md and skills/morph-ppt-3d/SKILL.md

## Links

- part of [OfficeCLI](../repo/iofficeai--officecli.md) (`repo:iofficeai/officecli`): method:animate-pptx-by-morph-with-shape-names-matched-across-slides inputs names 'officecli'
- uses [PowerPoint deck](../format/pptx.md) (`format:pptx`): method:animate-pptx-by-morph-with-shape-names-matched-across-slides summary names 'powerpoint'
