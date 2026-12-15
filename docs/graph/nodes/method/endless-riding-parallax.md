# Endless riding landscape with correct parallax

Method · `method:endless-riding-parallax`

Keep cumulative travel as one number feeding road, wheels, plants and odometer; recycle a finite set of instances once they clear the view; parent distant landmarks to a slow layer so near ground passes fast and far vistas move slowly.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/endless-riding-parallax/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: endless runner, infinite road, parallax

## When to use

Motorcycle rides or endless runners with near and far layers.

## Decide

Use one travel station for everything; recycle only after an instance has cleared the visible region.

## Inputs

Speed curve, road and verge pieces, vista objects.

## Method

Integrate distance from speed; reuse road instances ahead of the camera with modular remainder on GPU and integer cycle on CPU for seeds; group distant landmarks; give finite vistas a small closed camera-relative loop; check side and chase views.

## Expected artifact

An endless scene.

## Check

At one focal length a marker at 10 units moves about ten times as far as one at 100 units; wheels stay on the ground; headless example check script.

## Failure clue

Wheel slip relative to road, visible popping of recycled pieces, float precision drift after long runs.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/endless-riding-parallax/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:endless-riding-parallax provenance names 'mengto skills'

## Linked from

- [Analytic assertions for camera and parallax invariants](../verifier/analytic-camera-invariant-assertions.md) (`verifier:analytic-camera-invariant-assertions`) verifies this
