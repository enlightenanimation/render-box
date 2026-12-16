# Describe a CAD object from measurements and three-view renders

Method · `method:describe-a-cad-object-from-measurements-and-three-view-renders`

Write an accessible, narratable description of a part or assembly from its measured bounding box and volume, three rendered views and a dimensioned drawing, rather than from its name or source.

- Source: https://github.com/partcad/partcad/blob/1e358c3fe054f065ba7e69f849b0ecbd3fc46286/ai-agents/common/skills/describe/SKILL.md
- Licence: Apache-2.0
- First published 2023-08-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/partcad/partcad)
- Also called: alt text for cad, cad description

## When to use

A CAD object needs a text description for catalogues, accessibility or search.

## Decide

Describe only what measurement and renders show.

## Inputs

Resolved object, measurements, three renders, optional dimensioned drawing.

## Method

1) Resolve the object. 2) Measure box and volume. 3) Render three views. 4) Render a dimensioned drawing for parts. 5) Write the description. 6) Persist it with the object.

## Expected artifact

A stored description tied to the object.

## Check

Every size stated matches the measurement; nothing claimed that the renders do not show.

## Failure clue

Description repeats the file name or invents features.

## Provenance

partcad/partcad ai-agents/common/skills/des-describe/SKILL.md

## Links

- part of [partcad](../repo/partcad--partcad.md) (`repo:partcad/partcad`): method:describe-a-cad-object-from-measurements-and-three-view-renders provenance names 'partcad partcad'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
