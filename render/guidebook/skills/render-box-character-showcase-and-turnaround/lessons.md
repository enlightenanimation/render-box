# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Rotate 360 degrees over N frames and render frames 0 to N minus 1 with linear interpolation. Otherwise: rendering frame N equal to frame 0 on the turntable; the loop stutters once per turn.
- Rotate the character under a fixed three-point rig; for toon looks fix the shade vector to the camera. Otherwise: lighting that turns with the character hides form; lighting fixed to the world changes the face every frame. Source: https://www.youtube.com/watch?v=4LhvcINgNxU
- Add a clay pass with a material override and a wireframe pass. Otherwise: showing only the beauty render; reviewers of character work ask for clay and wireframe. Source: https://www.reddit.com/r/blender/comments/1traaro/
- Pose with a line of action and test the silhouette as a black fill first. Otherwise: a symmetric T-pose as the hero still reads as unfinished. Source: https://www.youtube.com/watch?v=KSRZg7PwgyU
- Pose bones, never vertices: ask for a rigged model or build the figure with `human.build`. Otherwise: posing an unrigged sculpt by hand in a script takes longer than rigging it. Source: https://www.reddit.com/r/blender/comments/10mi5fl/
- Check each expression against neutral with `measure.visual` expect changed. Otherwise: expression sheets where two faces look the same at thumbnail size.
- Compare at 640 px or below and treat it as a seam check, not a detail check. Otherwise: comparing turntable frames at full size with `measure.visual`, which decodes at most 640 px.

## Common failures and their fixes

- The hero render is an A-pose. Fix: always pose; shift weight to one leg, turn the head off-axis.
- Flat light hides the form. Fix: add the rim and lower the fill to one third of the key.
- The turntable stutters at the loop. Fix: linear interpolation and exclude the final duplicate frame.
- The character changes size during the turn because the pivot is off-centre. Fix: parent to an empty at the bounding-box centre on the ground.
- Shoulders and hips collapse in stress poses. Fix: repair weights before polishing materials; do not hide it with a pose.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From MengTo/Skills/agent-skills/3d/rig-modular-characters/SKILL.md (MIT; headings and section 5 read).**
- Order: fix identity and scale; make a separate view sheet for each part (face, hair, outfit pieces); generate detailed parts and fit the outfit to the body; bind a rig an animator can edit; give the motion weight; export and inspect.
- Hand-held props: fit one rigid grip socket to the closed palm and parent the prop once; for two hands, drive the second wrist to a second contact on the handle with IK.
- Cloth and hair: pin roots to head, shoulders or waist, damp the free segments, limit against the body, and run cyclic clips through warm-up cycles before baking so the loop closes.
- Run check: sample hip, knee and ankle at contact, lift, swing and toe-off in one space.
- Maps to `image.sheet` (part views), `blender.check`, `model.preview`, `hair.batch`.
