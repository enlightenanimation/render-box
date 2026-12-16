# Pull purchasable STEP parts into an assembly

Method · `method:pull-purchasable-step-parts-into-an-assembly`

Find catalog parts (servos, motors, boards, fasteners, bearings) as downloadable STEP models and place them in a CAD assembly instead of modeling them.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/text-to-cad/skills/step-parts/SKILL.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: cad library, off-the-shelf parts, step.parts

## When to use

An assembly needs named off-the-shelf components.

## Decide

Use a real catalog model when the part is bought; model only custom parts.

## Inputs

Part names or specs.

## Method

Search the catalog; evaluate dimensions against need; download STEP; import and mate in the assembly.

## Expected artifact

STEP files placed in the assembly.

## Check

Imported dimensions match datasheet values.

## Failure clue

Wrong variant (shaft size, voltage) downloaded.

## Provenance

github.com/autonomous-ai/openharness store/agents/text-to-cad/skills/step-parts

## Links

- implements [STEP (ISO 10303)](../format/step.md) (`format:step`): method:pull-purchasable-step-parts-into-an-assembly summary names 'step'
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): graph-locators.json: definition read in autonomous-ai/openharness at 3a347819fc7c4cd2089b728e0cc3d3d3670b15a2, store/agents/text-to-cad/skills/step-parts/SKILL.md
- part of [text-to-cad](../repo/earthtojake--text-to-cad.md) (`repo:earthtojake/text-to-cad`): method:pull-purchasable-step-parts-into-an-assembly provenance names 'text to cad'
