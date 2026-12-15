# Hold an IK bend plane through a near-straight pose

Method · `method:hold-an-ik-bend-plane-through-a-near-straight-pose`

Keep an elbow from flipping when the target nearly straightens the chain.

- Source: docs/methods-animation-motion.md#hold-an-ik-bend-plane-through-a-near-straight-pose
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-animation-motion.md#hold-an-ik-bend-plane-through-a-near-straight-pose)

## Decide

Author a pole direction and define a fallback when its projected direction is too small to resolve reliably. Keep the previous well-defined plane or another documented rig reference.

## Expected artifact

Read the signed elbow side and endpoint error through the passage. The stable case retains its intended bend side until it again receives a meaningful pole direction.

## Check

Move a toy two-link target nearly to full extension while the raw pole samples jitter to opposite sides of the target line. Compare immediate sign changes with a declared small-magnitude fallback.

## Failure clue

Read the signed elbow side and endpoint error through the passage.

## Provenance

[Kurble/bevy_mod_inverse_kinematics at pinned source](https://github.com/Kurble/bevy_mod_inverse_kinematics/blob/e2405629c544641535c6a82b296d8b90e335fb56/README.MD) · [Terms](https://github.com/Kurble/bevy_mod_inverse_kinematics/blob/e2405629c544641535c6a82b296d8b90e335fb56/README.MD) (README declares MIT or Apache-2.0, at recipient’s option).
