# Compare local gravity multipliers with a shared world setting

Method · `method:compare-local-gravity-multipliers-with-a-shared-world-setting`

A museum demonstration can compare how several props react to simulated weight differences in one shot. Changing the shared field makes a reference prop fall differently too.

- Source: docs/methods-simulation-physics.md#compare-local-gravity-multipliers-with-a-shared-world-setting
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-simulation-physics.md#compare-local-gravity-multipliers-with-a-shared-world-setting)

## Decide

Use a body-specific multiplier and carry one untouched control in the same scene. Start all specimens with matched pose and velocity.

## Expected artifact

The reference follows the shared scene acceleration, zero remains stationary and the half-factor body drops half as far within tolerance.

## Check

Release three otherwise identical bodies with factors zero, one half and one. Measure drop before any floor contact.

## Provenance

[Pinned upstream reference](https://github.com/jrouwe/JoltPhysics/blob/a307256c9485d7f4af5a0cd18392a67881e73fbc/Samples/Tests/General/GravityFactorTest.cpp#L28) · [Upstream terms](https://github.com/jrouwe/JoltPhysics/blob/a307256c9485d7f4af5a0cd18392a67881e73fbc/LICENSE#L3) (MIT).
