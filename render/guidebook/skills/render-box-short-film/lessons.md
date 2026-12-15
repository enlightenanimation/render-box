# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Render one look frame, save one look file, and compare every shot's first frame to it. Otherwise: starting final renders before the look is fixed, so shots drift apart. Source: https://www.youtube.com/watch?v=I-zvS2fJTm8
- List hard cuts only; `measure.cuts` cannot see a dissolve. Otherwise: planning dissolves and expecting the cut check to pass.
- Use Cycles' Toon BSDF with Freestyle today; add the EEVEE route when the engine is live. Otherwise: sending a toon short to a route that needs EEVEE's Shader to RGB. (GPU machines only.)
- Send the whole range once; it splits into items of 24 frames on separate machines. Otherwise: rendering frame by frame in separate calls.
- Set `width` and `height` on every `media.concat` call; its default is 1080x1920. Otherwise: joining shots without setting the canvas, and getting a vertical frame with black bars.
- One character, one place, one change; viewers reward finished shorts over ambitious fragments. Otherwise: writing a story with more characters and places than a small team can finish. Source: https://www.reddit.com/comments/1t6i690

## Common failures and their fixes

- Scope too large to polish. Fix: cut to one location and under 12 shots before previs.
- Animating before the animatic is locked. Fix: no final frame until the board and animatic agree.
- Look drifts between shots. Fix: one shared look file; render the look frame first and compare each shot to it with `measure.visual`.
- Music added at the end fights the cut. Fix: choose tempo first, or solve it from the cut with `score.from_cuts`.
- The vertical version crops out the action. Fix: reframe each shot with its own camera or crop window.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From scenario-labs/skills `scenario-blender-previs-storyboard` (MIT).**
- Not verified: `to_track_quat('-Z','Y')` and CONSTANT key interpolation are standard Blender names but were not checked in the Blender source.
- **What it teaches** (the skill credits Blender Studio's Hjalti Hjalmarsson for the method).
- Before any shot, write the list of beats of information, one fact a line; group consecutive beats into shots. A missing beat means the idea is never tested fairly.
- Stage it as theatre first (one locked camera) to judge the acting; the same beats told in shots ran about twice as long.
- Treat every frame as a storyboard drawing: 10 frames a shot, keys held (CONSTANT), an alternative on the next frame, the winner on the tenth; export stills and find timing in the edit.
- When in doubt, camera at eye height; for two characters split their eye heights. Lock the lens early by comparing two; poses built for one lens do not survive a lens change. No lens jump on a cut.
- Scene rules: metric, Z up, character roots at the feet, one camera per shot bound to a timeline marker.
- **Mapping.** Beat list = look definition; held-key blocking rendered by `previs.render`; `board.from_previs` makes the sheet; A/B alternatives are sibling world states. **Loop position:** define the look, then judge and compare before any final render.
