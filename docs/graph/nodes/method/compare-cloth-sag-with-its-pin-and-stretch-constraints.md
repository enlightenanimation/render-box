# Compare cloth sag with its pin and stretch constraints

Method · `method:compare-cloth-sag-with-its-pin-and-stretch-constraints`

Measure how a pinned fabric swatch sags and stretches under two constraint settings.

- Source: docs/methods-simulation-physics.md#compare-cloth-sag-with-its-pin-and-stretch-constraints
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-simulation-physics.md#compare-cloth-sag-with-its-pin-and-stretch-constraints)

## Decide

For a simple fabric display, keep the rest cloth, pin mask and material constraints editable. Decide whether the picture needs plausible sag, stable seams or measured stretch. Declare length and frame units.

## Expected artifact

Save source mesh, constraints, sampled positions and an overlay showing the pin and edge witnesses. Check the declared stretch limits before baking the clip. If cloth simulation is unavailable, use hand-authored reference silhouettes and keep the state test pending.

## Check

Pin two top corners of a small regular mesh and let the lower corners sag. Compare two stiffness settings with the same pins and run a control that removes one pin. Measure both pin positions, selected edge-length changes and lower-corner displacement.

## Failure clue

Compare two stiffness settings with the same pins and run a control that removes one pin. Check the declared stretch limits before baking the clip.

## Provenance

[PositionBasedDynamics cloth example](https://github.com/InteractiveComputerGraphics/PositionBasedDynamics/blob/10a70bc146a97873dc3c8fef372f5217e010542e/pyPBD/examples/cloth_collision.py) · [MIT notice](https://github.com/InteractiveComputerGraphics/PositionBasedDynamics/blob/10a70bc146a97873dc3c8fef372f5217e010542e/LICENSE)

## Links

- uses [pin](../tool/pin.md) (`tool:pin`): docs/methods-simulation-physics.md#compare-cloth-sag-with-its-pin-and-stretch-constraints names pin
