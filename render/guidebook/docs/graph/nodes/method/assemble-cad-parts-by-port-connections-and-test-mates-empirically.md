# Assemble CAD parts by port connections and test mates empirically

Method · `method:assemble-cad-parts-by-port-connections-and-test-mates-empirically`

Lay out an assembly on sketches, then replace coordinates with port-to-port connections grown from a root; when a mate comes out wrong, build one throwaway assembly holding every candidate port and turn and read back where each landed.

- Source: https://github.com/partcad/partcad/blob/1e358c3fe054f065ba7e69f849b0ecbd3fc46286/ai-agents/common/skills/gen-assembly/SKILL.md
- Licence: Apache-2.0
- First published 2023-08-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/partcad/partcad)
- Also called: assembly generation, mates, ports and interfaces

## When to use

Composing generated or reused parts into an assembly that must stay correct when parts change.

## Decide

Prefer connections between declared ports over absolute coordinates; settle doubtful mates by instantiating hypotheses, not by reasoning about kernel arithmetic.

## Inputs

Part list, placement sketch, port/interface declarations.

## Method

1) Decompose and inventory parts. 2) Place on sketches, write the assembly. 3) Group repeats into sub-assemblies. 4) Swap coordinates for connections in a grown order; a turn is a relative difference. 5) For a wrong joint, instantiate all candidates beside the reference placement and keep the match. 6) Validate, render, measure.

## Expected artifact

An assembly file using connections, plus renders from several angles.

## Check

Each conversion step leaves placements unchanged (measured); renders match the layout.

## Failure clue

Mate offsets guessed repeatedly with different wrong answers; construction order reused as connection order.

## Provenance

partcad/partcad ai-agents/common/skills/des-assy-gen, des-interfaces-add (SKILL.md)

## Links

- part of [partcad](../repo/partcad--partcad.md) (`repo:partcad/partcad`): method:assemble-cad-parts-by-port-connections-and-test-mates-empirically provenance names 'partcad partcad'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
- uses [Generate a CAD part requirements-first with measured dimensions](generate-a-cad-part-requirements-first-with-measured-dimensions.md) (`method:generate-a-cad-part-requirements-first-with-measured-dimensions`): read in partcad/partcad at 79ccf448fb07: ai-agents/common/skills/des-assy-gen/SKILL.md
