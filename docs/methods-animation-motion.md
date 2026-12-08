# Verified Methods: Animation, Rigging & Motion

Ten meaning-checked, permissively licensed methods for keyframes, springs, IK/rigging, looping, and timing.

Every method below was read in full, checked for meaning and test/verify consistency, and linked to a pinned permissive upstream source.

## Author a motion repeat gap as a held sample

A deliberate beat between repetitions is visible even when both iterations have the same speed. Uniformly stretching their keyframes replaces a pause with slower motion.

### Choose

Add the repeat gap after the outgoing active interval and hold its endpoint until the next start appropriate to the repeat mode.

### Test

Encode one one-second sweep with a quarter-second gap. Sample a moving frame, two points inside the gap and the next start.

### Verify

Both gap samples match the last completed pose. Stretching the original sequence keeps moving through at least one of them.

[Pinned upstream reference](https://github.com/motiondivision/motion/blob/783bbf14e32bd6e1f0d3bc37315ea75abae89c7a/packages/framer-motion/src/animation/sequence/create.ts#L306) · [Upstream terms](https://github.com/motiondivision/motion/blob/783bbf14e32bd6e1f0d3bc37315ea75abae89c7a/LICENSE.md#L1) (MIT).

## Bind a mechanism joint to its parent frame

An editable hinge should stay attached when its assembly is moved or turned after a part has been placed.

### Choose

Store the joint origin and axis relative to the parent and the moving part's rest transform separately. Evaluate the joint angle on a copy of the rest transform. Give the rest frame and joint limits independent editable controls.

### Test

Use an asymmetrical flap whose hinge is away from the parent origin. Translate and turn the parent before applying the same 90° hinge pose. Compare a parent-space pivot with a pivot frozen at its original world position.

### Verify

Read the pivot and two marked vertices from the transformed geometry. One landmark on the hinge stays fixed in parent space, the tip maintains its lever length, and the zero pose reproduces the authored rest geometry.

[Joint and local-frame API](https://github.com/Sandflow-ai/sand3d/blob/07f0e41d9c1cba1edd36e9cd4c76e27f11541e5d/docs/api.md) · [Apache-2.0 notice](https://github.com/Sandflow-ai/sand3d/blob/07f0e41d9c1cba1edd36e9cd4c76e27f11541e5d/LICENSE).

## Carry cue timing through multiple fragmented MP4 runs

A fragment without a new base may continue at the previous fragment's end.

### Choose

Keep each fragment's base, sample durations and composition timing under the track timescale. Derive a missing continuation only when a preceding end is known.

### Test

Build two test runs with timebase 1,000, base 400 and lengths 80 and 120 ticks, then a run without its own base.

### Verify

The next run starts at 600 ticks before any composition offset. A segment without a provable predecessor is flagged as timing-unknown.

[Pinned upstream reference](https://github.com/shaka-project/shaka-player/blob/0f69376343f2cb8367e667c608215d2e2c0541b0/lib/text/mp4_vtt_parser.js#L145) · [Upstream terms](https://github.com/shaka-project/shaka-player/blob/0f69376343f2cb8367e667c608215d2e2c0541b0/LICENSE) (Apache-2.0).

## Carry release velocity into an interruptible motion spring

A drawer released toward its destination should continue in that direction while a counter-motion release should visibly slow or reverse. Equal release coordinates do not imply equal initial conditions.

### Choose

Transfer the gesture velocity into a spring that settles by displacement and speed. Use a fixed-end easing when the cut must land on a scheduled frame.

### Test

Release from the same coordinate with positive, zero and negative velocities. Sample the first two post-release frames and the eventual resting position.

### Verify

The initial slopes retain the velocity signs and all trials settle at the target. The zero-velocity rival starts flat at every release.

[Pinned upstream reference](https://github.com/motiondivision/motion/blob/783bbf14e32bd6e1f0d3bc37315ea75abae89c7a/packages/motion-dom/src/animation/generators/spring.ts#L307) · [Upstream terms](https://github.com/motiondivision/motion/blob/783bbf14e32bd6e1f0d3bc37315ea75abae89c7a/LICENSE.md#L1) (MIT).

## Check a damped spring lesson with a closed energy budget

A damped toy spring can visibly settle while its modeled energy transfers between named terms.

### Choose

Keep spring position, velocity and modeled damping separate. Use mechanical energy and recorded damping loss as independent diagnostics before choosing a visual decay curve.

### Test

Build a synthetic unit-stiffness spring displaced by 2 units with zero initial velocity. Compare an undamped reference with a damped case and a visual-only decay that does not update the reported energy.

### Verify

Initial spring energy is two units. The undamped model should preserve it within tolerance and the damped model should lose mechanical energy consistently with its damping term. Save both traces.

[modelica/ModelicaStandardLibrary at pinned source](https://github.com/modelica/ModelicaStandardLibrary/blob/7ac7a113d1dc96042e0e3d62db8d1c24093a5d99/Modelica/Mechanics/Translational/Components/SpringDamper.mo) · [Terms](https://github.com/modelica/ModelicaStandardLibrary/blob/7ac7a113d1dc96042e0e3d62db8d1c24093a5d99/LICENSE) (BSD-3-Clause).

## Check object jump timing independently from its destination

Two audio object paths can have the same authored positions but different movement between blocks.

### Choose

Carry jump policy and interpolation duration with each change in position. Verify gain trajectories around the boundary using identical source audio.

### Test

Move an object from left to right with an instant jump and with a short interpolation. Decode gains just before, at and after the boundary.

### Verify

Both finish at the right location. Only the interpolation candidate shows the expected intermediate gains within its authored interval.

[Pinned upstream reference](https://github.com/ebu/libadm/blob/aed1ac5aea2844da374712a2b51339a09485df6f/include/adm/elements/audio_block_format_objects.hpp#L115) · [Upstream terms](https://github.com/ebu/libadm/blob/aed1ac5aea2844da374712a2b51339a09485df6f/LICENSE) (Apache-2.0).

## Choose a GLB motion representation from the reopened asset

### Choose

Start from the receiver’s motion requirements. An editable rigid part can move with a named node and local pivot. A receiver that requires imported skin data needs a real skin, joint indices, weights and inverse bind matrices. One influence per vertex preserves rigid motion through a skin. Deforming skin or morph controls need their own pose and attachment tests.

### Test

Hold geometry, basis, units, rest transforms and the intended joint action. Reopen both versions if available. Inspect the actual nodes, skin influence counts and control clips. Compare a fixed hinge, the animated part, an unaffected sibling and one nested child at the same times.

### Verify

The reopened representation must meet the receiver’s requirements. Matching surface positions establish the measured pose agreement. An armature requirement still has to be checked directly. For a changing surface, inspect the actual deformation around the attachment.

[Kiln exporter](https://github.com/uilianks/kiln/blob/48a65ab0b4bbfb956efb916e955be9d79c63b8a9/src/core/gltf.ts#L254-L276) · [Kiln terms](https://github.com/uilianks/kiln/blob/48a65ab0b4bbfb956efb916e955be9d79c63b8a9/LICENSE) · [AnyMachine import check](https://github.com/apekshik/anymachine/blob/d7b9bbdba880cad7ea654f561956b08ac1252d23/backpacks/scripts/verify_glb.py#L1-L24) · [AnyMachine terms](https://github.com/apekshik/anymachine/blob/d7b9bbdba880cad7ea654f561956b08ac1252d23/LICENSE) (MIT).

### Distinguishing check

Measure: Read the emitted nodes, joints, influence counts and clip names. Compare rest, midpoint and endpoint positions around a named articulation and a held sibling.
Control: Keep source geometry, scale, axes, pivot and animation time fixed while comparing exports.
Inputs: Bind both candidate GLBs, the editable asset and pivot definitions, the axis and unit declaration, the receiver’s required representation, the named clip and its sample times.

| Outcome | Pattern | Next step |
| --- | --- | --- |
| `rigid-parts` | Reopened movement is carried by named rigid nodes or by one joint influence per vertex, and fixed siblings stay fixed. The declared receiver can consume that representation. | [Verify the reopened hinge at its named poses](./verify-a-named-glb-hinge-clip-at-reopened-poses.md) before scheduling the preview. |
| `deforming-surface` | The receiver needs changing surface shape and the opened asset carries a deforming control through joint blends or morph deltas. | [Measure the actual mesh bind and rig rest states](./keep-the-mesh-bind-pose-separate-from-the-rig-rest-pose.md) before comparing the deformed pose. |

## Hold an IK bend plane through a near-straight pose

Keep an elbow from flipping when the target nearly straightens the chain.

### Choose

Author a pole direction and define a fallback when its projected direction is too small to resolve reliably. Keep the previous well-defined plane or another documented rig reference.

### Test

Move a toy two-link target nearly to full extension while the raw pole samples jitter to opposite sides of the target line. Compare immediate sign changes with a declared small-magnitude fallback.

### Verify

Read the signed elbow side and endpoint error through the passage. The stable case retains its intended bend side until it again receives a meaningful pole direction.

[Kurble/bevy_mod_inverse_kinematics at pinned source](https://github.com/Kurble/bevy_mod_inverse_kinematics/blob/e2405629c544641535c6a82b296d8b90e335fb56/README.MD) · [Terms](https://github.com/Kurble/bevy_mod_inverse_kinematics/blob/e2405629c544641535c6a82b296d8b90e335fb56/README.MD) (README declares MIT or Apache-2.0, at recipient’s option).

## Keep a hidden rig active when a visible prop follows its node

Removing an invisible rig can make a prop stop following its animated contact.

### Choose

Separate skeleton evaluation from its render visibility. Bind the visible prop to a named node and inspect a second frame after hiding geometry.

### Test

Animate an unseen stand with a visible dangling paper label. Hide the model, then disable its pose update as a rival.

### Verify

Model hiding preserves the label trajectory. Disabling pose evaluation leaves a visibly stale contact.

[Pinned upstream reference](https://github.com/stride3d/stride-docs/blob/1093e4487afb8c12bd24a004dac818fd3325109c/en/manual/animation/model-node-links.md#L41) · [Upstream terms](https://github.com/stride3d/stride-docs/blob/1093e4487afb8c12bd24a004dac818fd3325109c/LICENSE.md) (MIT).

## Keep a performance loop range separate from its alternating direction

A gallery demonstration can begin and end on reserved source poses while alternating between them. Changing the direction setting alone still traverses the original range.

### Choose

Define in and out points in source time. Apply the iteration direction separately and specify whether an edge frame is repeated by the delivery format.

### Test

Render a 1–3 second section of a five-second labeled sequence for two alternating passes. Sample start, turnaround and final source time.

### Verify

The sampled anchor sequence is 1, 3, 1 and protected lead-in and tail labels never appear.

[Pinned upstream reference](https://github.com/theatre-js/theatre/blob/6ea82b938ea49609489f6377ded693ccc6ee8f5b/packages/core/src/sequences/TheatreSequence.ts#L32) · [Upstream terms](https://github.com/theatre-js/theatre/blob/6ea82b938ea49609489f6377ded693ccc6ee8f5b/packages/core/package.json#L4) · [Alternative notice](https://github.com/theatre-js/theatre/blob/6ea82b938ea49609489f6377ded693ccc6ee8f5b/README.md#L104) (Apache-2.0 for @theatre/core).
