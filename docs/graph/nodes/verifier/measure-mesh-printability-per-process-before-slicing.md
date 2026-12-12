# Measure mesh printability per process before slicing

Verifier · `verifier:measure-mesh-printability-per-process-before-slicing`

A fact-only geometry tool measures overhangs, wall thickness and support volume of a mesh; the workflow compares those facts with per-process DfAM limits (FDM, SLS, SLA, metal PBF, MJF) and suggests an orientation.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/text-to-cad/skills/dfam-check/SKILL.md
- Also called: design for additive manufacturing, dfam, overhang check, wall thickness

## Links

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): graph-locators.json: definition read in autonomous-ai/openharness at 3a347819fc7c4cd2089b728e0cc3d3d3670b15a2, store/agents/text-to-cad/skills/dfam-check/SKILL.md
- part of [text-to-cad](../repo/earthtojake--text-to-cad.md) (`repo:earthtojake/text-to-cad`): read in autonomous-ai/openharness at 3a347819fc7c: store/agents/text-to-cad/skills/dfam-check/SKILL.md names 'earthtojake text to cad'
- verifies [STL](../format/stl.md) (`format:stl`): read in autonomous-ai/openharness at 3a347819fc7c: store/agents/text-to-cad/skills/dfam-check/SKILL.md names 'stl'
- verifies [Dry-run and statically check slicer output before printing](../method/dry-run-and-statically-check-slicer-output-before-printing.md) (`method:dry-run-and-statically-check-slicer-output-before-printing`): read in autonomous-ai/openharness at 3a347819fc7c: store/agents/text-to-cad/skills/dfam-check/SKILL.md names 'gcode'
