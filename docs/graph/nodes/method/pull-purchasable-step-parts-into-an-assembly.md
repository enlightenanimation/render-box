# Pull purchasable STEP parts into an assembly

Method · `method:pull-purchasable-step-parts-into-an-assembly`

Find catalog parts (servos, motors, boards, fasteners, bearings) as downloadable STEP models and place them in a CAD assembly instead of modeling them.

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

- implements [STEP (ISO 10303)](../format/step.md) (`format:step`)
- part of [text-to-cad](../repo/earthtojake--text-to-cad.md) (`repo:earthtojake/text-to-cad`)
