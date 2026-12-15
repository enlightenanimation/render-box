# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Three variants per species, random scale and rotation, density by slope. Otherwise: one plant model repeated; the scene reads as a pattern. Source: https://www.reddit.com/r/blender/comments/1rytkyn/
- Add volume or depth-based haze so contrast falls with distance. Otherwise: no haze; far hills are as dark as near ones and depth collapses. Source: https://www.reddit.com/r/blender/comments/12xhf3g/
- Transfer normals from a smooth blob so a crown shades as one mass. Otherwise: shading each leaf card by its own normal. Source: https://www.youtube.com/watch?v=DEgzuMmJtu8
- Use a near terrain and a far terrain and raise detail only near the camera. Otherwise: high terrain resolution everywhere; memory and time are spent where the camera never looks.
- Give one object 25 to 40 % of the frame and lead to it with a path or light. Otherwise: no focal object; a pretty but empty place. Source: https://www.reddit.com/r/blender/comments/1rock0f/
- Use volumes for stills and far sky, painted sky for long shots. Otherwise: volume clouds in a long animated shot; frames exceed the wall time.

## Common failures and their fixes

- No focal point: even detail everywhere. Fix by clearing space around one subject and lighting it brightest.
- Visible repetition in scatter: one asset at one scale. Fix with three variants, random rotation and scale, and density masks.
- Flat depth: all layers the same value. Fix with fog, a darker foreground and a lighter background.
- Toy-like scale in a realistic scene: features too large or noise too regular. Fix by adding small-scale breakup and real-size reference objects.
- Renders too slow: grass and trees everywhere. Fix by scattering only inside the camera view and by distance bands.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From arjun988/blender-skills: environment-artist, set-dressing, scene-assembly (MIT).**
- **What they add**: kit piece roles with counts (corner 2 to 4 variants, edge 2 to 3 lengths, fill 3 to 5, door or window 2 to 4, shared trim); a human-scale reference always in the scene; dressing by story beat: pick one beat, place 3 to 7 props that sell it, add 1 or 2 wear cues, then stop; density by zone (hero zone high intent and low noise, midground supporting clusters, background silhouette only, camera path kept clear).
- **Agent loop**: define the look (the beat list is part of the look brief) and add complexity (dressing pass after layout is locked).

**From EL4CTEO/blender-skills, blender-time-of-day/SKILL.md (MIT).**
- Not verified: that the disc lights the scene, and the grey-card figures (need a render).
- **What it teaches**: mood as one named call that builds a world, a mood collection (sun or moon, fog volume, accent lights) and an optional grade, leaves the user's objects alone, and is replaced whole on re-run. Named times: noon, morning, afternoon, golden, sunrise, sunset, blue hour, night, moonless. Physical anchors: a Sun lamp is the sun (sharp shadows in both engines) with the sky texture's own sun disc off so the scene is not lit twice; noon sun about 4 W/m2 puts an 18 percent grey card at mid grey under AgX at exposure 0; each preset meters a virtual grey card and scales the environment to a target (noon 1.0, golden 0.85, sunset 0.7, blue hour 0.35, night 0.2, moonless 0.1); moon as a Sun lamp at 0.3 W/m2, cool tint; fog density is 3.912 divided by visibility in metres (clear 5000 to 20000, haze 1000 to 3000, mist 500 to 1000, fog 100 to 500), with exposure compensation so fog reads dense and not dark.
- **Agent loop**: define the look (pick a named time and a visibility before any geometry), judge (grey-card value is a measurable check: `measure.visual` on a card object), add complexity (mood is the last layer).
- **Maps to**: `blender.render`, `video.grade_match` for the grade. Also serves column Photoreal 3D.
- **Does not transfer**: sky node enum names are the source's claim for 5.x; confirm.
- A camera read from one photograph (GeoCalib) holds roll and pitch to under a degree, but its focal length drifts most on a level, wide view where perspective says little about the lens: give the known focal length whenever the lens is known, and undistort wide-angle plates first. Source: GeoCalib, Veicht et al., ECCV 2024 (https://github.com/cvg/GeoCalib).
