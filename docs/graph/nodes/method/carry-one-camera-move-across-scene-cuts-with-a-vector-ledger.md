# Carry one camera move across scene cuts with a vector ledger

Method · `method:carry-one-camera-move-across-scene-cuts-with-a-vector-ledger`

Plan every scene cut of a multi-scene motion video as a ledger row (axis, signed direction, technique), stamp the master-timeline seam code from it and verify numerically, so the film reads as one continuous move.

- Source: https://github.com/heygen-com/hyperframes/blob/f2aa3c60e2860f37228a0c7b0405189e52304f60/.agents/skills/motion-doctrine/SKILL.md
- First published 2026-03-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/heygen-com/hyperframes)
- Also called: cut the curve, motion doctrine, seam ledger, vector law, velocity-matched cut, zoom-through

## When to use

A video with several scenes on one master timeline where cuts feel like separate slides.

## Decide

Pick one dominant direction for ordinary cuts; spend other vectors (up, push, pull, burst) only for meaning; keep axis, sign and speed equal on both sides of every cut.

## Inputs

Scene list, cut times on the frame grid, the element that carries motion on each side.

## Method

Write ledger.json with one row per cut (exit and entry axis and sign, selectors, technique); fix mismatched rows in the plan, not the easing; stamp the seam tweens from the ledger (mirrored in/out eases, partial travel, blur for Z cuts); hand-author only match cuts and morphs with a concrete carrier; chain motion causally (click, impact, reveal) so effects start on the causing frame; then run the numeric seam gate.

## Expected artifact

index.html with a generated seam block plus ledger.json.

## Check

Seam gate exits 0: per cut, both sides move at the cut frame, same axis and sign, matched speed, carriers aligned within tolerance.

## Failure clue

Grow-from-small entry after a receding exit (mirrored Z); scenes settling to rest before the cut; consecutive cuts in opposite directions; crossfades with no carrier.

## Provenance

heygen-com/hyperframes .agents/skills/motion-doctrine/SKILL.md, .agents/skills/cut-the-curve/SKILL.md, .agents/skills/seam-craft/SKILL.md

## Links

- part of [HyperFrames](../repo/heygen-com--hyperframes.md) (`repo:heygen-com/hyperframes`): method:carry-one-camera-move-across-scene-cuts-with-a-vector-ledger provenance names 'heygen com hyperframes'
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): method:carry-one-camera-move-across-scene-cuts-with-a-vector-ledger provenance names 'hyperframes'
- verifies [Seam gate (vector ledger check for HTML video cuts)](../verifier/seam-gate-vector-ledger-check.md) (`verifier:seam-gate-vector-ledger-check`): read in heygen-com/hyperframes at 1fbc45f589b4: .claude/skills/cut-the-curve/examples/gsap-implementation.md

## Linked from

- [Seam gate (vector ledger check for HTML video cuts)](../verifier/seam-gate-vector-ledger-check.md) (`verifier:seam-gate-vector-ledger-check`) verifies this
