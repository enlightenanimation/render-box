# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Keep the camera level and use `shift_y`. Otherwise: tilting the camera to fit a tall room; verticals converge and the room looks amateur.
- Stay at 18 to 24 mm and move the camera back through a hidden wall. Otherwise: wide lens below 18 mm to show the whole room; furniture stretches at the edges. Source: https://www.youtube.com/watch?v=0U49OwXJluE
- Put the plan in a data file, build from it, and measure walls back within 2 cm. Otherwise: tracing the plan by eye; rooms drift from the drawing.
- Light through real openings; raise samples to 512 or more with denoise. Otherwise: lighting with hidden fill lights instead of the windows. Source: https://www.youtube.com/watch?v=0U49OwXJluE
- Set latitude, longitude, date and hour (Sun Position) or compute it in the script. Otherwise: guessing the sun angle for a real site.
- Move at walking pace or slower, 0.5 to 1 m per second, with eased starts. Otherwise: a fast walkthrough; viewers feel sick and noise shows.

## Common failures and their fixes

- Rooms feel wrong though nothing is obviously broken: scale is off. Fix by checking door and ceiling heights against the plan and applying object scale.
- Leaning walls in stills: the camera is pitched. Fix by setting camera pitch level and using vertical lens shift.
- Windows burnt white and corners black: exposure for one zone. Fix with AgX, window area lights and lower sun strength.
- A walkthrough that causes discomfort: fast moves, rotation while translating, or a wide lens under 18 mm. Fix with one move type per leg, under 1 m a second, 20 to 28 mm.
- Showroom emptiness: no small objects or wear. Fix with props on surfaces, textiles, plants and roughness variation, near the camera only.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From arjun988/blender-skills: archviz and realistic-style (MIT).**
- **What they teach**: order of work: scale check, greybox, final modelling, materials, cameras, lighting (HDRI plus practical lamps as mesh lights), render, grade. Cameras: verticals kept straight (lens shift, not tilt) and 24 to 35 mm for interiors. Scale anchors to assert in a check: door 2.03 to 2.13 m, eye height 1.6 to 1.7 m, brick 65 by 215 mm, car height 1.4 to 1.6 m. Glass, frames and furniture in separate collections.
- **Agent loop**: define the look (focal length and vertical rule are part of the brief), judge (dimension assertions through `blender.check` before any render; vertical-line check through `measure.layout`).

**From shinyobjectz/raea, blender-rendering and blender-environment-kits (repository under the Functional Source License: studied, nothing copied).**
- Interior light paths: at least 4 diffuse bounces, clamp indirect 5 to 10; denoise with albedo and normal passes.
- Kit metrics to gate on: walls 3 to 4 m, doors at least 1 by 2.2 m, stairs 0.18 by 0.28 m, 0.5 m snap.
