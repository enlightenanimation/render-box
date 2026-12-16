# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Merge duplicate vertices, fix normals and overlaps, or scale up, apply and retry. Otherwise: automatic weights fail with a bone-heat error on a mesh with doubles or flipped normals. Source: https://www.reddit.com/r/blender/comments/ahpcyh/
- Keep the metarig's bone chains connected and rolls consistent; fit by moving joints, then generate. Otherwise: rigify generation errors after moving metarig bones freely. Source: https://www.reddit.com/r/blender/comments/10mi5fl/
- Export deform bones only, or use a game-rig feature set. Otherwise: exporting a control rig to a game engine brings hundreds of control bones. Source: https://www.reddit.com/r/blender/comments/1i5q5kc/
- Use foot_lock and ground in clean-up and read skate and penetration in the report after each pass. Otherwise: retargeted capture slides at the feet and floats at the hips. Source: https://www.reddit.com/r/mocap/comments/1xu3f90/
- Protect contact frames, low-pass only the rest (jitter_hz), then fix arcs. Otherwise: cleaning capture by smoothing everything removes the contacts that sell weight. Source: https://www.youtube.com/watch?v=TLdLwbi6OVE
- End one frame before the repeat and match velocity as well as pose. Otherwise: a walk loop whose first and last frames are the same pose doubles a frame. Source: https://www.youtube.com/watch?v=7T6yOk5n-zk
- Always render stress poses (arms up, deep squat, twist) before animating. Otherwise: trusting an automatic rigger's output unseen; users report bad shoulders and fingers. Source: https://www.reddit.com/r/TopologyAI/comments/1w3bhie/
- Set max_skate in m/s (default 0.15; 0.05 for strict cycles). Otherwise: reading foot skate as a distance; `measure.motion` reports a speed.

## Common failures and their fixes

- Twisted forearms or flipped knees after retarget: bones matched to the wrong source joints, or twist bones left unmapped. Fix: read the bone map in the report and pass a hand-written `bone_map` table; the engine itself handles differing rest poses.
- Feet slide in the loop: speed and stride do not match after scaling. Fix: scale root travel by leg length, lock feet, or switch to in place.
- A pop at the loop point. Fix: cut on a full stride and blend pose and velocity over 4 to 8 frames.
- Automatic weights fail or bind to the wrong limb. Fix: merge duplicate vertices and repair normals; use the proxy-and-transfer ladder; separate fingers and thighs before binding.
- The export plays wrong in an engine: control bones or scale leaked into the file. Fix: bake to deform bones only, apply scale, validate, and load it once outside Blender.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From scenario-labs/skills/skills/dcc/blender/scenario-blender-animation/SKILL.md (MIT).**
- Timing at 24 fps: snappy pose change 2 to 3 frames after a hold; hold to read an idea 6 frames; settle 1 to 2 frames (4 soft); reaction about 6 frames after the stimulus; eye dart 1 to 2 frames, brow 3 to 10; smear 1 frame; head lag in a cycle 2 to 3 frames, foot offset 1 frame; slow-in covers 80% of the remaining distance per in-between. Gravity is 0.01703 m per frame squared.
- Gates for `measure.motion` and `blender.preview`: foot slip under 1 mm on planted frames; lowest point never under the floor (sample sub-frames); IK leg under 0.99 of full length when meant bent; holds do not drift; subject at least 12 to 15% of frame height; sharp turns in a path only at contacts.
- Faults and fixes: all blocking turned to Bezier floats (keep pillars constant, spline the body only); an eased heel curve slides the foot (VECTOR handles during contact); AUTO handles drift a hold (use AUTO_CLAMPED); jaw open on every syllable chatters (big opens on accents only); straight legs at push-off stretch the IK.

**From jefftan969/dycraft/.claude/skills/mocap_reference/SKILL.md (Apache-2.0).**
- Library form for `motion.match`: each library carries notes (bodies, credit terms, frame rate, up axis, units, rest frame, joints), an `index.txt` with one line per clip (clip, start-end seconds, label, notes, tab-separated) and a joint map per target rig. One grep over all indexes finds a clip. Before use, import the clip alone, read its frame range and root path, and draw a few frames.

**From willy92wins/DayZ-Modding-Knowledge-Pack/skills/dayz-mixamo-retarget/SKILL.md (MIT, marked experimental by its author).**
- For `motion.retarget` on an unknown skeleton: fuzzy-match bone names with an alias table (handles `mixamorig:` prefixes), show the map, and store the corrected map per source and target pair so the guess runs once. We lack the stored reviewed map: keep it as a file in the world state.
