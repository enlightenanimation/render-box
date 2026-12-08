# PartCAD quality test against fixed requirements

Verifier · `verifier:partcad-qual-test-against-fixed-requirements`

Run pc qual test for ports, interfaces and physics, run every declared simulation, look at renders, then judge the object against its declared requirements, which the checker may not edit; an unmet requirement is a finding, not something to rewrite.

- Source: https://github.com/partcad/partcad/blob/main/ai-agents/common/skills/qual-test/SKILL.md
- Licence: Apache-2.0
- Also called: pc qual test, requirements gate

## Links

- part of [partcad](../repo/partcad--partcad.md) (`repo:partcad/partcad`)
- verifies [STEP (ISO 10303)](../format/step.md) (`format:step`)
- verifies [Generate a CAD part requirements-first with measured dimensions](../method/generate-a-cad-part-requirements-first-with-measured-dimensions.md) (`method:generate-a-cad-part-requirements-first-with-measured-dimensions`)
