# Complex rigging: lane toolkit sheet: what Render Box does today, and what is not available yet

The lane covers giving a mesh or a drawing a skeleton and weights, moving a clip from one skeleton to another, cleaning and looping motion, and secondary motion.

## What Render Box does today

Operation names below were checked against the operation table of this release. Read each operation's own entry (`render_ops`) for its current parameters before a call.

| Operation | What it does | What it cannot do |
| --- | --- | --- |
| `human.build` | Builds one realistic human with MPFB2, skinned, with rig `game_engine`, `default`, `default_no_toes` or `mixamo`, and 52 face shapes. | Only realistic humans from its own asset pack; no stylized, anime, animal or supplied mesh. |
| `motion.match` | Picks and joins clips from the image's motion library along a path described in words. | The library is humanoid and internal; the shared library holds no character clips; no game action sets by name. |
| `rig.build` | Any rig a script writes as JSON: bones, controls (IK, tracking, copied rotation, stretch) and weights, automatic, envelope or vertex by vertex | Fits no bone to the model for you; not yet verified on a hosted machine |
| `motion.retarget` | Puts a clip (BVH, FBX, GLB or strips) on a .blend with one armature; bone maps `cmu`, `mixamo_names`, `game_engine`, `rigify`; clean-up with jitter filter, drift, ground, foot lock, limits; reports jerk, skate, penetration. | No VRM, Unreal, MMD or CloudRig maps; no hand contact lock; no key reduction; no hold on twos; no loop closing; no additive exaggeration. |
| `video.mocap` | Reads one person's body motion from footage (MIT model). | One person, whole body in frame, still camera; no hands or face. |
| `video.pose_track` | Body and face landmarks from video. | 2D-first; not a clean 3D clip. |
| `measure.motion` | Measures a motion file: skate, penetration, limits, jerk. | Does not fix anything. |
| `puppet.render` | Draws a 2D cut-out puppet from a rig file, curves, a motion file and face curves. | Rigid parts only: no mesh deform, no springs, no view swap; the rig file is written by hand. |
| `blender.check`, `blender.preview`, `blender.render` | Run any Blender Python, so Rigify (bundled) can be scripted today. | No rig-specific checks; every agent rewrites the fitting, binding and stress test. |
| `hair.batch`, `physics.*` | Strand hair and rigid-body simulation. | Not wired to character rigs for follow-through. |

## Not available yet

These toolkits are adopt-ready by their declared licence but have no operation in this release, and most are not in the image (the main skill file says so when one is). The operation names in this section are proposals: do not call them. Each `spec` is a design note kept with the project's research.

- **Quaternius Universal Animation Library** (CC0 / n.a.): 250 named game cycles for `motion.match`. Proposed as: package in the library. Size: under 0.1 GB. Spec `01-motion-clip-collection`.
- **Rigify, fitted by script** (GPL inside Blender / n.a.): `rig.build`: control rig for humans, quadrupeds, birds from measured landmarks. Proposed as: new operation (Blender Python, already in the image). Size: 0. Spec `02-rig-build-rigify`.
- **Retarget presets and holds** (own code; names read from GPL add-ons as facts): VRM, Unreal, MMD, CloudRig maps; hand lock; key reduction; `hold: N`; loop closing. Proposed as: wider `motion.retarget`. Size: 0. Spec `03-retarget-presets-and-holds`.
- **skin-tokens.cpp** (Apache-2.0 / MIT): `rig.auto`: skeleton and weights for any mesh, or weights for a given skeleton. Proposed as: new operation (binary in the image). Size: 1.25 GB. Spec `04-rig-auto-skin-tokens-cpp`.
- **Robust Skin Weights Transfer** (MIT; replace its six libigl calls with trimesh and scipy): `rig.weight_transfer`: clothes and accessories skinned from the body. Proposed as: new operation. Size: 0. Spec `08-rig-weight-transfer`.
- **VRM Add-on for Blender** (MIT and GPL-3.0-or-later per the index): anime avatars in and out with fixed skeleton, spring bones. Proposed as: Blender extension. Size: small. Spec `09-vrm-addon`.
- **SMEAR** (GPL-3.0-or-later): smear frames on fast limbs. Proposed as: Blender extension, or our own offset-by-velocity. Size: 0. Spec `11-smear-frames`.
- **Animated Drawings** (MIT): `puppet.from_drawing`: a drawing becomes a moving puppet. Proposed as: new operation (reuse its retarget-to-2D code). Size: 0 with our own detection. Spec `12-puppet-from-drawing`.
- **Rigby2D as `puppet.rig`** (Apache-2.0): a layered PSD becomes the puppet rig file. Proposed as: new operation, owned by procedural graphics. Size: 0. Spec `rigby2d`.
- **Mesh deform and springs in `puppet.render`** (own code): bendy parts and swinging hair. Proposed as: wider operation. Size: 0. Spec `10-secondary-motion-springs`.
- **Dem Bones** (BSD-3-Clause): bake any deformation to bones. Proposed as: new operation. Size: 0. Spec `17-rig-bake-to-bones-dem-bones`.
- **BVH Motion Retargeter contact solver** (MIT): root and chain solved together at contacts. Proposed as: wider `motion.retarget`. Size: 0. Spec `18-retarget-contact-solver`.

Found and licence-clear, with no spec written yet:

- **Native skinning ladder** (GPL inside Blender; 0): automatic weights, voxel-proxy fallback, 4-influence cap, corrective smooth, inside `rig.build`. No spec yet.
- **Wiggle 2, or closed-form springs** (GPL-3.0 / n.a.; 0): follow-through on hair, tails, cloth tips. No spec yet.
- **CloudRig** (GPL-3.0-or-later; 0): film-grade generated rigs. No spec yet.
- **GameRig, Unity Rig** (GPL-2.0 / GPL-3.0-or-later; 0): engine-ready deform skeletons. No spec yet.
- **vrm-rigify** (MIT; 0): animator controls on a VRM. No spec yet.
- **Pose Shape Keys** (GPL-3.0-or-later; 0): corrective shapes at shoulders and hips. No spec yet.
- **Kinema** (GPL-3.0-or-later, MIT; 0): machines posed from a physics model. No spec yet.
- **Skill text** (MIT; 0): rigging step order and review pack from Blender Agent Skills and character-factory-skills; repair checklist from ai-3d-character-pipeline. No spec yet.

## What published guides teach

Notes in our own words from the sources named in each heading (listed in `SOURCES.md`). A tool named here has no operation of its own unless the table above lists one; check that the image has it before relying on it, and treat its settings as starting points to verify.

### akillness/jeo-skills/.agent-skills/unirig/SKILL.md (MIT)

For proposed `rig.auto` (proposed, not in this release): collect four facts first (asset format and poly count; goal: skeleton only, skin only or full rig; hardware; whether hand control of the skeleton is required). Route: no skeleton, skeleton stage; skeleton exists or was hand-edited, skin stage; original geometry and materials must survive, merge stage. Route out to Rigify when the user needs named controls, IK or constraints: learned riggers give deform skeletons, not control rigs.

Loop place: define the look, look up. Does not transfer: its CUDA install checks (this skill chose skin-tokens.cpp).

### https://www.youtube.com/watch?v=e_COc0ZVHr0 (YouTube standard licence: cite, copy nothing)

A walk cycle from half the poses. Mark Masters, 379k views.
- 24 frames. Contact pose on frame 0; copy it and paste it mirrored on frame 12; copy frame 0 to frame 24.
- Then the down pose on frame 3 (mirrored on 15), the passing pose on 6 (mirrored on 18), the up pose on 9 (mirrored on 21). Key every control on each pose frame.
- Only four poses are made by hand; mirroring gives the other four and interpolation the frames between. Offsets and polish come after the cycle reads.
- Ours: render frames 0 to 23, since 24 repeats 0.
Operations: `blender.render`, `image.sheet` (the eight pose frames).
Agent loop: **write source** (four poses), **judge** (the planted foot does not slide during contact), **add complexity** (arms, hips, overlap).
Does not transfer: the rig it uses.

Not verified: the paste-flipped pose operator was not checked. Treat them as leads to look up, not as names to type.
