# Carry authored compliance through a time-step change in a position solver

Method · `method:carry-authored-compliance-through-a-time-step-change-in-a-position-solver`

A deforming soft joint can stiffen when the frame substep changes if a position constraint uses a coefficient tied to the old step.

- Source: docs/methods-simulation-physics.md#carry-authored-compliance-through-a-time-step-change-in-a-position-solver
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-simulation-physics.md#carry-authored-compliance-through-a-time-step-change-in-a-position-solver)

## Decide

Keep the authored compliance separate from its time-discretized coefficient. Recompute the solver coefficient with the currently chosen step according to the integrator's rule. Record load, mass, iterations, and the measured extension at common times.

## Expected artifact

Both runs use the same physical compliance. Report the converged extension and residual within a declared tolerance, and inspect any deliberately uncorrected step-dependent stiffness change.

## Check

Use one synthetic weight on one compliant constraint and step it at two substep durations. Compare the settled displacement or matching reference trace with a control reusing the old step-scaled coefficient.

## Failure clue

Compare the settled displacement or matching reference trace with a control reusing the old step-scaled coefficient.

## Provenance

[Pinned upstream reference](https://github.com/InteractiveComputerGraphics/PositionBasedDynamics/blob/10a70bc146a97873dc3c8fef372f5217e010542e/PositionBasedDynamics/XPBD.cpp#L39) · [Upstream terms](https://github.com/InteractiveComputerGraphics/PositionBasedDynamics/blob/10a70bc146a97873dc3c8fef372f5217e010542e/LICENSE) (MIT).
