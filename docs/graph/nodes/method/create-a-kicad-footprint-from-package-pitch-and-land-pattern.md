# Create a KiCad footprint from package pitch and land pattern

Method · `method:create-a-kicad-footprint-from-package-pitch-and-land-pattern`

Have an agent compute pad positions from datasheet pitch and land pattern and write a KiCad footprint with correct layers, courtyard, silkscreen and fab outline, then review it against IPC-7351.

- Also called: PCB footprint generation, kicad footprint, kicad_mod, land pattern

## When to use

A part has no library footprint and an agent must author one.

## Decide

Origin at the pad-pattern centre, millimetres, SMD versus through-hole layer sets, pin 1 square.

## Inputs

Package type, pitch, pad size, drill size from the datasheet; target library.

## Method

Place pads from pitch around the origin. SMD pads on copper, paste and mask; through-hole on all copper and mask with a drill. Courtyard 0.25 mm beyond pads at 0.05 mm lines; silkscreen body outline at 0.12 mm not touching pads; fab outline with pin-1 mark at 0.10 mm; reference above, value below. Write with the footprint tool, then run the checklist and fix pads.

## Expected artifact

A .kicad_mod footprint in the target library.

## Check

IPC-7351 checklist: pad size, courtyard clearance, silk not on pads, pin-1 marker, drill ≥ lead + 0.3 mm, layer sets, centred anchor.

## Failure clue

Silk over pads, pin 1 indistinct, drill too small for the lead, off-centre origin.

## Provenance

mixelpixx/KiCAD-MCP-Server src/prompts/footprint.ts; docs/FOOTPRINT_SYMBOL_CREATOR_GUIDE.md

## Links

- part of [KiCAD-MCP-Server](../repo/mixelpixx--kicad-mcp-server.md) (`repo:mixelpixx/kicad-mcp-server`)
- requires [KiCad](../tool/kicad.md) (`tool:kicad`)
- uses [KiCad PCB file](../format/kicad-pcb.md) (`format:kicad-pcb`)

## Linked from

- [IPC-7351 footprint review checklist](../verifier/ipc-7351-footprint-review-checklist.md) (`verifier:ipc-7351-footprint-review-checklist`) verifies this
