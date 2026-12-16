# Generate a CAD part requirements-first with measured dimensions

Method · `method:generate-a-cad-part-requirements-first-with-measured-dimensions`

Write the part's requirements before modelling, settle every dimension on sketches, author the CAD script, then validate, render several angles and measure against targets; requirements are never edited to make a check pass.

- Source: https://github.com/partcad/partcad/blob/1e358c3fe054f065ba7e69f849b0ecbd3fc46286/ai-agents/common/skills/gen-part/SKILL.md
- Licence: Apache-2.0
- First published 2023-08-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/partcad/partcad)
- Also called: partcad part generation, requirements first cad

## When to use

An agent must turn a description, drawing or reference model into a parametric part.

## Decide

Separate what the user requires (written as requirements) from how you model it; measure stated or shown dimensions before they reach the model.

## Inputs

Description, optional images, drawings, 3D reference, existing requirements.

## Method

1) Read description and requirements; mm and degrees, base on z=0. 2) Choose representation. 3) Write a dimension table; measure drawings exactly (SVG) or in calibrated pixels. 4) Author and register the script with requirements. 5) Run the qual test. 6) Render several views, measure the part, compare with the reference and iterate on the error.

## Expected artifact

A registered part that passes its quality test, with renders and a measured dimension table.

## Check

pc qual test passes; measured bounding box and features match the dimension table within tolerance.

## Failure clue

A requirement was relaxed to pass; dimensions read by eye from a picture; origin not on the floor.

## Provenance

partcad/partcad ai-agents/common/skills/des-part-gen, des-sketch-gen, des-params-add, req-add (SKILL.md)

## Links

- part of [partcad](../repo/partcad--partcad.md) (`repo:partcad/partcad`): method:generate-a-cad-part-requirements-first-with-measured-dimensions provenance names 'partcad partcad'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0

## Linked from

- [Assemble CAD parts by port connections and test mates empirically](assemble-cad-parts-by-port-connections-and-test-mates-empirically.md) (`method:assemble-cad-parts-by-port-connections-and-test-mates-empirically`) uses this
- [PartCAD quality test against fixed requirements](../verifier/partcad-qual-test-against-fixed-requirements.md) (`verifier:partcad-qual-test-against-fixed-requirements`) verifies this
