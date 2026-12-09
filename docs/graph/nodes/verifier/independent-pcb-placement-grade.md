# Independent PCB placement grade

Verifier · `verifier:independent-pcb-placement-grade`

A separate verifier trusts nothing the placer said: recompute the board hash, grade at the project's declared rules, run assembly checks (pads off outline, parts in mating regions, bodies through the board) and write a verdict.

- Source: https://github.com/drandyhaas/kicadroutingtools/blob/main/.claude/skills/plan-pcb-placement/references/verifier.md
- Also called: pcb verifier, placement grade

## Links

- part of [KiCadRoutingTools](../repo/drandyhaas--kicadroutingtools.md) (`repo:drandyhaas/kicadroutingtools`)
- verifies [KiCad PCB file](../format/kicad-pcb.md) (`format:kicad-pcb`)
- verifies [Place a PCB by functional groups from datasheet layouts](../method/place-a-pcb-by-functional-groups-from-datasheet-layouts.md) (`method:place-a-pcb-by-functional-groups-from-datasheet-layouts`)
