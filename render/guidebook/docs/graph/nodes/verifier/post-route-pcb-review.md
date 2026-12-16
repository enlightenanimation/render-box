# Post-route PCB review

Verifier · `verifier:post-route-pcb-review`

Sign-off QA of a routed board: DRC, connectivity and orphan stubs, length or time match groups within tolerance, meander spacing, ground return vias near high-speed nets, impedance and differential pairs, ending in a pass/fail report with next actions.

- Source: https://github.com/drandyhaas/kicadroutingtools/blob/7986ddf0e916f175ad4e3a64f5658cdc0ac2acf4/.claude/skills/review-routed-board/SKILL.md
- Also called: pcb sign-off, routed board review

## Links

- part of [KiCadRoutingTools](../repo/drandyhaas--kicadroutingtools.md) (`repo:drandyhaas/kicadroutingtools`): verifier:post-route-pcb-review locator names 'drandyhaas kicadroutingtools'
- uses [Headless KiCad ERC and DRC before ordering a board](kicad-headless-erc-drc.md) (`verifier:kicad-headless-erc-drc`): verifier:post-route-pcb-review summary names 'drc'
- verifies [KiCad PCB file](../format/kicad-pcb.md) (`format:kicad-pcb`): read in drandyhaas/kicadroutingtools at 6708668ccdae: tests/oracle/constraint_agreement.py names 'kicad pcb'
