# Check a damped spring lesson with a closed energy budget

Method · `method:check-a-damped-spring-lesson-with-a-closed-energy-budget`

A damped toy spring can visibly settle while its modeled energy transfers between named terms.

- Source: docs/methods-animation-motion.md#check-a-damped-spring-lesson-with-a-closed-energy-budget
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-animation-motion.md#check-a-damped-spring-lesson-with-a-closed-energy-budget)

## Decide

Keep spring position, velocity and modeled damping separate. Use mechanical energy and recorded damping loss as independent diagnostics before choosing a visual decay curve.

## Expected artifact

Initial spring energy is two units. The undamped model should preserve it within tolerance and the damped model should lose mechanical energy consistently with its damping term. Save both traces.

## Check

Build a synthetic unit-stiffness spring displaced by 2 units with zero initial velocity. Compare an undamped reference with a damped case and a visual-only decay that does not update the reported energy.

## Provenance

[modelica/ModelicaStandardLibrary at pinned source](https://github.com/modelica/ModelicaStandardLibrary/blob/7ac7a113d1dc96042e0e3d62db8d1c24093a5d99/Modelica/Mechanics/Translational/Components/SpringDamper.mo) · [Terms](https://github.com/modelica/ModelicaStandardLibrary/blob/7ac7a113d1dc96042e0e3d62db8d1c24093a5d99/LICENSE) (BSD-3-Clause).
