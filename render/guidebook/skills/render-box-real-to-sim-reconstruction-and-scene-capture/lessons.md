# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Common failures and their fixes

- No tag: scale 10 to 15 % off, so every mass is 30 to 50 % off (volume goes with the cube).
- Meshing the unseen side: a cup with no bottom; cap on the support plane.
- The floor as a mesh: objects jitter and sink. Use a plane.
- Robot scanned instead of loaded: no joints, wrong inertia.
- Too many hulls on a grasped object: slow and sticky contact; start at threshold 0.05.
- Joint fitted from states under 10° apart: axis direction is noise.
- Camera frame mistaken for robot frame: everything is rotated by the mount angle.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From robosimstudio/robosimstudio/examples/live/AGENTS.md (Apache-2.0).**
- **
- checked: 13 Dec 2026 against 6 files of robosimstudio/robosimstudio held on disk (50146 characters); its licence was read as Apache-2.0 when pulled; the terms of the note were matched against that text by script.

**From real2worlds2real/real2worlds2real/real2sim/skills/review-articulation/SKILL.md (MIT).**
- **Teaches:** an acceptance check for a reconstructed joint: type (revolute or prismatic), signed local axis, finite limits in degrees or metres stated explicitly, every moving mesh a descendant of the joint and no static mesh, sampled motion of mesh points (not the object origin: a centred turntable's origin never moves) following the axis, renders at lower, middle and upper limit with the part still attached at the pivot and not passing through the body. Reject a part merely placed open beside its housing. Fix the source and rebuild; never patch the export.
- checked: 13 Dec 2026 against 6 files of real2worlds2real/real2worlds2real held on disk (125582 characters); its licence was read as MIT when pulled; the terms of the note were matched against that text by script.

**From real2worlds2real twin-capture, align-reference-camera, review-silhouette (MIT).**
- **Teaches:** capture needs task roles for each object, calibrated cameras and one known dimension; a camera can be recovered from a dimensioned object in a single photo; shape, pose and framing faults are separated by overlaying the model's silhouette on masks from several calibrated views. **Maps to:** `image.segment`, `real2sim.fit_pose`, `measure.mesh_match`. **
- checked: 13 Dec 2026 against 3 files of real2worlds2real/real2worlds2real held on disk (14948 characters); its licence was read as MIT when pulled; the terms of the note were matched against that text by script.

**From openrobokit/roboskills/src/roboskills/tools/coacd/SKILL.md (MIT).**
- **Teaches:** working defaults: threshold 0.05, visual mesh decimated to 20,000 faces, at most 32 hulls; lower the threshold for concave things (mugs, bowls). Pitfall: a single-view or non-watertight mesh still decomposes, but its hidden side is invented; check openings and thin walls before trusting contact. **Maps to:** `mesh.collision`. **
- checked: 13 Dec 2026 against 1 file of openrobokit/roboskills held on disk (1062 characters); its licence was read as MIT when pulled; the terms of the note were matched against that text by script.
