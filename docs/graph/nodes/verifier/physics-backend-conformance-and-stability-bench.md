# Physics backend conformance and stability bench

Verifier · `verifier:physics-backend-conformance-and-stability-bench`

One contract suite and timing scenes (pyramid, mixed pile, jointed chain, query storm) run for every physics backend; each scene reports whole-frame time and a plain stability readout so speed cannot hide a slumping stack.

- Source: repo:renzora/engine crates/renzora_physics/tests/conformance/
- Also called: Box2D pyramid benchmark, physics conformance

## Links

- part of [engine](../repo/renzora--engine.md) (`repo:renzora/engine`)
- uses [physics.measure](../op/physics.measure.md) (`op:physics.measure`)
