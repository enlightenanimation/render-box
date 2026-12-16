# Bind a rigid-body checkpoint to its replay inputs

Method · `method:bind-a-rigid-body-checkpoint-to-its-replay-inputs`

A solver snapshot can preserve the moving state while the authored bodies, collision settings and replay clock live elsewhere.

- Source: docs/methods-simulation-physics.md#bind-a-rigid-body-checkpoint-to-its-replay-inputs
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-simulation-physics.md#bind-a-rigid-body-checkpoint-to-its-replay-inputs)

## Decide

Save the solver checkpoint with the checked simulation inputs, checkpoint tick, fixed step and executor version. Keep notes and appearance outside the measured inputs where they have no effect on simulation. Retain the compatible source that constructs the bodies in the original order.

## Expected artifact

The caption change can reuse the earlier trace when its replay inputs and continued samples agree. If simulation inputs change, run the requested version and verify the changed motion. Keep the original replay available under its own inputs.

## Check

Save a falling ball before it reaches a plate. Reopen the checkpoint after changing a caption, then again after changing the solid plate to a sensor. Compare actual scene settings and step size, followed by a short trace of positions, velocities and events. Measure: Compare the replay settings, checkpoint and simulation clock on the saved and edited scenes. Reopen each saved state on the declared runtime and sample the same continued ticks. Control: Hold checkpoint bytes, initial body identities and reported sample ticks fixed. Test a presentation edit separately from an edit to the simulation inputs. Inputs: Bind the checkpoint digest and tick, runtime build, body order and settings, collision roles, step size and continued sample hashes. | Outcome | Pattern | Next step | | --- | --- | --- | | `replay-inputs-match` | The simulation settings, checkpoint, clock and continuation agree. Only presentation changed. | Reuse the checked motion. When the next edit depends on surface support, check what the contact does to the later motion. | | `replay-inputs-changed` | An input that can affect the resumed motion, such as a collision role or step size, changed even if the checkpoint bytes agreed. | Construct the edited scene at the declared clock, reopen its state and compare the new trace before using it for a render or cue. |

## Provenance

[Upstream State Recorder](https://github.com/jrouwe/JoltPhysics/blob/1a14e5e68d25c425a70fd1f04dcad21339176615/Jolt/Physics/StateRecorder.h#L106-L108) · [Snapshot example](https://github.com/jrouwe/JoltPhysics.js/blob/4a180925b90660a19b75ae576bd8abca6673bf71/Examples/snapshot.html#L43-L93) · [Terms](https://github.com/jrouwe/JoltPhysics/blob/1a14e5e68d25c425a70fd1f04dcad21339176615/LICENSE) (MIT).

## Linked from

- [Sensor stream bit-replay audit](../verifier/sensor-stream-bit-replay-audit.md) (`verifier:sensor-stream-bit-replay-audit`) verifies this
