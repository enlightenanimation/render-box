# Verified Methods: Simulation, Cloth & Particles

Ten meaning-checked, permissively licensed methods for rigid-body checkpoints, cloth constraints, particles, and position solvers.

Every method below was read in full, checked for meaning and test/verify consistency, and linked to a pinned permissive upstream source.

## Bind a navigation bake to the collision surface and agent

A saved navigation mesh can still load after a terrain edit. Keep the bake with the geometry and build settings that produced it.

### Choose

Identify the collision triangles or walkable spans, world transform and mask used by the baker. Check that a visible floor or overhang is present in those inputs before treating it as a navigation constraint. Save the builder version, agent radius and height, climb and slope bounds, and grid settings with the output. Track picture and review-note changes outside the bake inputs when they do not affect those values.

### Test

Bake two terrain banks connected by a bridge. Change a caption, then narrow the bridge by changing only the walkable geometry. Reopen the earlier bake in both versions. Read the authored collision inputs first. Rebuild the geometry change and query both bakes using the same actor and endpoints.

### Verify

Reuse a bake when its inputs are unchanged and a reopened query agrees. A changed mask or mesh can invalidate the bake while the source height raster stays byte-identical. An actor setting used by the baker changes the bake identity. Retain the old bake for its own revision and read back the replacement before using it in a shot or simulation.

[Pinned Recast generator](https://github.com/isaac-mason/recast-navigation-js/blob/8a2ece9f8b4947fcb328e17c7ac76c41744021b3/packages/recast-navigation-generators/src/generators/generate-solo-nav-mesh.ts#L280-L325) · [JavaScript terms](https://github.com/isaac-mason/recast-navigation-js/blob/8a2ece9f8b4947fcb328e17c7ac76c41744021b3/LICENSE) (MIT) · [Recast terms](https://github.com/isaac-mason/recastnavigation/blob/599fd0f023181c0a484df2a18cf1d75a3553852e/License.txt) (zlib).

### Distinguishing check

Measure: Compare the current collision geometry, transform, walkability mask and agent build settings with the inputs that produced the opened navigation mesh. Verify which floor or overhang triangles actually entered the build. Sample the same endpoint pair on the matching bake.
Control: Compare a presentation-only edit and a collision edit at the same coordinates. Keep the route query settings and selected actor fixed while comparing the bake inputs.
Inputs: Bind the collision mesh or span hashes, world transform, walkability mask, agent and grid settings, builder version, saved navigation mesh and the query endpoints.

| Outcome | Pattern | Next step |
| --- | --- | --- |
| `bake-inputs-match` | The geometry, transform and builder settings still match the opened bake and a control query reopens with the same result. | Reuse the bake and [check the current actor’s clearance](./check-passage-clearance-with-the-authored-navigation-radius.md) if a passage remains blocked. |
| `bake-inputs-changed` | The opened file belongs to older collision or agent settings, even though the surface looks similar or the height raster matches. | Bake the requested collision inputs and agent settings, reopen the replacement and repeat the held query before staging travel. |

## Bind a rigid-body checkpoint to its replay inputs

A solver snapshot can preserve the moving state while the authored bodies, collision settings and replay clock live elsewhere.

### Choose

Save the solver checkpoint with the checked simulation inputs, checkpoint tick, fixed step and executor version. Keep notes and appearance outside the measured inputs where they have no effect on simulation. Retain the compatible source that constructs the bodies in the original order.

### Test

Save a falling ball before it reaches a plate. Reopen the checkpoint after changing a caption, then again after changing the solid plate to a sensor. Compare actual scene settings and step size, followed by a short trace of positions, velocities and events.

### Verify

The caption change can reuse the earlier trace when its replay inputs and continued samples agree. If simulation inputs change, run the requested version and verify the changed motion. Keep the original replay available under its own inputs.

[Upstream State Recorder](https://github.com/jrouwe/JoltPhysics/blob/1a14e5e68d25c425a70fd1f04dcad21339176615/Jolt/Physics/StateRecorder.h#L106-L108) · [Snapshot example](https://github.com/jrouwe/JoltPhysics.js/blob/4a180925b90660a19b75ae576bd8abca6673bf71/Examples/snapshot.html#L43-L93) · [Terms](https://github.com/jrouwe/JoltPhysics/blob/1a14e5e68d25c425a70fd1f04dcad21339176615/LICENSE) (MIT).

### Distinguishing check

Measure: Compare the replay settings, checkpoint and simulation clock on the saved and edited scenes. Reopen each saved state on the declared runtime and sample the same continued ticks.
Control: Hold checkpoint bytes, initial body identities and reported sample ticks fixed. Test a presentation edit separately from an edit to the simulation inputs.
Inputs: Bind the checkpoint digest and tick, runtime build, body order and settings, collision roles, step size and continued sample hashes.

| Outcome | Pattern | Next step |
| --- | --- | --- |
| `replay-inputs-match` | The simulation settings, checkpoint, clock and continuation agree. Only presentation changed. | Reuse the checked motion. When the next edit depends on surface support, [check what the contact does to the later motion](./verify-support-after-a-contact-notification.md). |
| `replay-inputs-changed` | An input that can affect the resumed motion, such as a collision role or step size, changed even if the checkpoint bytes agreed. | Construct the edited scene at the declared clock, reopen its state and compare the new trace before using it for a render or cue. |

## Carry authored compliance through a time-step change in a position solver

A deforming soft joint can stiffen when the frame substep changes if a position constraint uses a coefficient tied to the old step.

### Choose

Keep the authored compliance separate from its time-discretized coefficient. Recompute the solver coefficient with the currently chosen step according to the integrator's rule. Record load, mass, iterations, and the measured extension at common times.

### Test

Use one synthetic weight on one compliant constraint and step it at two substep durations. Compare the settled displacement or matching reference trace with a control reusing the old step-scaled coefficient.

### Verify

Both runs use the same physical compliance. Report the converged extension and residual within a declared tolerance, and inspect any deliberately uncorrected step-dependent stiffness change.

[Pinned upstream reference](https://github.com/InteractiveComputerGraphics/PositionBasedDynamics/blob/10a70bc146a97873dc3c8fef372f5217e010542e/PositionBasedDynamics/XPBD.cpp#L39) · [Upstream terms](https://github.com/InteractiveComputerGraphics/PositionBasedDynamics/blob/10a70bc146a97873dc3c8fef372f5217e010542e/LICENSE) (MIT).

## Carry fractional births across particle steps

Particle emission should keep its rate when the simulation or preview steps change.

### Choose

Accumulate a fractional birth budget between ticks and keep the leftover after emitting whole particles.

### Test

At a rate of five per second, compare one second as four quarter-second steps and ten tenth-second steps. Round each batch individually for the control.

### Verify

Both accumulated schedules must produce five births with the same total time and final remainder. Save birth IDs and times and inspect the difference from the per-step rounded preview.

[libgdx/libgdx at pinned source](https://github.com/libgdx/libgdx/blob/dc55e4e4ee476f7562c999619048dbc14576fa8c/gdx/src/com/badlogic/gdx/graphics/g2d/ParticleEmitter.java) · [Terms](https://github.com/libgdx/libgdx/blob/dc55e4e4ee476f7562c999619048dbc14576fa8c/LICENSE) (Apache-2.0).

## Check the integral of a particle density kernel across grid changes

The brightest voxel from a deposited particle can change as the grid becomes finer even when the represented particle weight remains constant.

### Choose

Keep a physical kernel width and total weight per particle. On each output grid, integrate the sampled density with its cell-volume measure. Account for truncated support near finite boundaries.

### Test

Deposit one synthetic weighted point on two grids with different spacings and compare the integrated values with the brightest sampled voxel. Repeat with the source placed near an open boundary.

### Verify

Changing spacing can change the peak. The integrated interior weight stays within the declared discretization tolerance, and boundary losses are measured or explicitly renormalized as the modeling choice requires.

[Pinned upstream reference](https://github.com/glotzerlab/freud/blob/bcaab493b64a1c3dd0d5ee06d0af74d5026422eb/freud/density.py#L186) · [Upstream terms](https://github.com/glotzerlab/freud/blob/bcaab493b64a1c3dd0d5ee06d0af74d5026422eb/LICENSE) (BSD-3-Clause).

## Compare a cloth collision-pair refresh with extra solver iterations

Additional solver iterations can refine known contacts and still miss a newly adjacent pair.

### Choose

Test refresh cadence independently from the solve budget, using a fast change in which pieces touch.

### Test

Move two fabric strips from separated to overlapping within one frame. Compare repeated solves with an unchanged candidate list and a refreshed candidate list.

### Verify

The refreshed run finds the new pair at its observed time. Repeating a solve without that pair does not produce the missing contact.

[Pinned upstream reference](https://github.com/NVIDIA-Omniverse/PhysX/blob/f87feb8a733d81fe168e427656bdcc11be104187/physx/include/PxDeformableSurface.h#L96) · [Upstream terms](https://github.com/NVIDIA-Omniverse/PhysX/blob/f87feb8a733d81fe168e427656bdcc11be104187/LICENSE.md) (BSD-3-Clause).

## Compare cloth sag with its pin and stretch constraints

Measure how a pinned fabric swatch sags and stretches under two constraint settings.

### Choose

For a simple fabric display, keep the rest cloth, pin mask and material constraints editable. Decide whether the picture needs plausible sag, stable seams or measured stretch. Declare length and frame units.

### Test

Pin two top corners of a small regular mesh and let the lower corners sag. Compare two stiffness settings with the same pins and run a control that removes one pin. Measure both pin positions, selected edge-length changes and lower-corner displacement.

### Verify

Save source mesh, constraints, sampled positions and an overlay showing the pin and edge witnesses. Check the declared stretch limits before baking the clip. If cloth simulation is unavailable, use hand-authored reference silhouettes and keep the state test pending.

[PositionBasedDynamics cloth example](https://github.com/InteractiveComputerGraphics/PositionBasedDynamics/blob/10a70bc146a97873dc3c8fef372f5217e010542e/pyPBD/examples/cloth_collision.py) · [MIT notice](https://github.com/InteractiveComputerGraphics/PositionBasedDynamics/blob/10a70bc146a97873dc3c8fef372f5217e010542e/LICENSE)

## Compare local gravity multipliers with a shared world setting

A museum demonstration can compare how several props react to simulated weight differences in one shot. Changing the shared field makes a reference prop fall differently too.

### Choose

Use a body-specific multiplier and carry one untouched control in the same scene. Start all specimens with matched pose and velocity.

### Test

Release three otherwise identical bodies with factors zero, one half and one. Measure drop before any floor contact.

### Verify

The reference follows the shared scene acceleration, zero remains stationary and the half-factor body drops half as far within tolerance.

[Pinned upstream reference](https://github.com/jrouwe/JoltPhysics/blob/a307256c9485d7f4af5a0cd18392a67881e73fbc/Samples/Tests/General/GravityFactorTest.cpp#L28) · [Upstream terms](https://github.com/jrouwe/JoltPhysics/blob/a307256c9485d7f4af5a0cd18392a67881e73fbc/LICENSE#L3) (MIT).

## Join reordered particle cache frames by ID

Keep trails attached to the same particle when row order changes in an exported cache.

### Choose

Require a stable integer ID to match surviving particles between frames, and preserve explicit births and deaths. Save ID-to-position rows before interpolation.

### Test

Start with A at X=0 and B at X=10. Move them to X=2 and X=12 while reversing the exported row order. Compare an ID join with joining by position in the file.

### Verify

Expect midpoint X=1 for A and X=11 for B. Check duplicate IDs are flagged and inspect the editable paths for false crossing.

[wdas/partio at pinned source](https://github.com/wdas/partio/blob/cb91fd734fce64d01a3ff8fc4f293e7142c1838a/src/lib/Partio.h) · [Terms](https://github.com/wdas/partio/blob/cb91fd734fce64d01a3ff8fc4f293e7142c1838a/LICENSE) (BSD-3-Clause conditions).

## Limit interaction after a constraint edit until lengths are remeasured

Changing a rest distance can expose an insufficient solve budget even when the preceding motion was stable.

### Choose

Keep target link lengths in editable data. Compare the residual after one sweep and after the intended iteration budget, with identical input positions.

### Test

Shorten the middle segment of a toy chain fixed at one end. Record the declared new length and the measured length after one, four and sixteen sweeps.

### Verify

The accepted step meets its declared residual threshold and the fixed endpoint remains unchanged. The one-sweep control shows an error marker rather than an apparently final diagram.

[subprotocol/verlet-js pinned source](https://github.com/subprotocol/verlet-js/blob/3293d409aafe3adfd56811849b9168cb84599c28/lib/constraint.js) · [Rights](https://github.com/subprotocol/verlet-js/blob/3293d409aafe3adfd56811849b9168cb84599c28/LICENSE) (MIT)
