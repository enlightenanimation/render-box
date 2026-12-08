# Post-route PCB review

Verifier · `verifier:post-route-pcb-review`

Sign-off QA of a routed board: DRC, connectivity and orphan stubs, length or time match groups within tolerance, meander spacing, ground return vias near high-speed nets, impedance and differential pairs, ending in a pass/fail report with next actions.

- Source: https://github.com/drandyhaas/kicadroutingtools/blob/main/.claude/skills/review-routed-board/SKILL.md
- Also called: pcb sign-off, routed board review

## Links

- part of [KiCadRoutingTools](../repo/drandyhaas--kicadroutingtools.md) (`repo:drandyhaas/kicadroutingtools`)
- uses [Headless KiCad ERC and DRC before ordering a board](kicad-headless-erc-drc.md) (`verifier:kicad-headless-erc-drc`)
- verifies [KiCad PCB file](../format/kicad-pcb.md) (`format:kicad-pcb`)
