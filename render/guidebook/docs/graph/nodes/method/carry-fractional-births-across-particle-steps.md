# Carry fractional births across particle steps

Method · `method:carry-fractional-births-across-particle-steps`

Particle emission should keep its rate when the simulation or preview steps change.

- Source: docs/methods-simulation-physics.md#carry-fractional-births-across-particle-steps
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-simulation-physics.md#carry-fractional-births-across-particle-steps)

## Decide

Accumulate a fractional birth budget between ticks and keep the leftover after emitting whole particles.

## Expected artifact

Both accumulated schedules must produce five births with the same total time and final remainder. Save birth IDs and times and inspect the difference from the per-step rounded preview.

## Check

At a rate of five per second, compare one second as four quarter-second steps and ten tenth-second steps. Round each batch individually for the control.

## Failure clue

Round each batch individually for the control. Save birth IDs and times and inspect the difference from the per-step rounded preview.

## Provenance

[libgdx/libgdx at pinned source](https://github.com/libgdx/libgdx/blob/dc55e4e4ee476f7562c999619048dbc14576fa8c/gdx/src/com/badlogic/gdx/graphics/g2d/ParticleEmitter.java) · [Terms](https://github.com/libgdx/libgdx/blob/dc55e4e4ee476f7562c999619048dbc14576fa8c/LICENSE) (Apache-2.0).
