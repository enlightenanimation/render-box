# Headless KiCad ERC and DRC before ordering a board

Verifier · `verifier:kicad-headless-erc-drc`

Run KiCad's own electrical and design rule checks headless after every schematic or board change, then measurements and a checklist before fabrication.

- Source: https://github.com/earthtojake/text-to-cad/blob/f288a308c42cac6fcc26f9a41a4338e6e85a653b/skills/pcb/SKILL.md
- Licence: MIT
- Also called: drc, erc, pcb check

## Links

- part of [text-to-cad](../repo/earthtojake--text-to-cad.md) (`repo:earthtojake/text-to-cad`): verifier:kicad-headless-erc-drc locator names 'earthtojake text to cad'
- requires [MIT](../licence/mit.md) (`licence:mit`): licence field: MIT
- requires [KiCad](../tool/kicad.md) (`tool:kicad`): verifier:kicad-headless-erc-drc summary names 'kicad'
- verifies [KiCad PCB file](../format/kicad-pcb.md) (`format:kicad-pcb`): read in drandyhaas/kicadroutingtools at 6708668ccdae: .claude/skills/review-routed-board/SKILL.md names 'kicad pcb'

## Linked from

- [Post-route PCB review](post-route-pcb-review.md) (`verifier:post-route-pcb-review`) uses this
