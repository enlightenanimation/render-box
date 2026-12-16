# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Reveal stroked paths by trimming them, from a fixed baseline, with lengths taken from the table. Otherwise: animating bars by scaling a rectangle from its centre, or restyling marks until values no longer read true. Source: https://www.youtube.com/watch?v=nHh0NRo8G2U
- One technique per map shot: push the camera in steps, then draw routes as trimmed strokes a few frames apart. Otherwise: moving the camera and the data at once on a map. Source: https://www.youtube.com/watch?v=JRCCTbBR2tI
- Keep one chart and change its state; hold each state 2 seconds after the move ends. Otherwise: cutting to a new chart for every point.
- Simplify the chart: fewer series, direct labels, units and source on every chart. Otherwise: shrinking type to fit too many series. Source: https://www.reddit.com/comments/1rmptfs
- OpenStreetMap-derived maps need a visible credit on the frame. Otherwise: using map data without credit.
- Re-read drawn values from the scene's data file as a check. Otherwise: trusting the eye that the chart matches the data. Source: https://www.reddit.com/comments/1w8ypf7

## Common failures and their fixes

- The chart is decoration and shows no claim. Fix: write the claim first and remove every series that does not serve it.
- Unlabelled axes or missing units. Fix: `measure.layout` plus a rule that every chart has a title, units and a source.
- Motion hides the value. Fix: hold each revealed value at least one second before the next change.
- Truncated or dual axes mislead. Fix: start bars at zero; say so when a line chart does not.
- Narration and picture drift. Fix: key reveals to word times, not to guessed seconds.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From iart-ai/motion-skills `chart-animation` (MIT).**
- **Every value comes from the current frame, never from wall-clock time or a library's own animation.** Turn off chart-library transitions (Chart.js `animation: false`, no D3 `.transition()`); on a HyperFrames page this is the same rule as seeking the timeline.
- A chart is two functions kept apart: a value scale (data units to pixels) and a frame interpolator (frame to eased progress). Ease the value, not only the opacity.
- The data's shape picks the chart: a speed-up is a staircase or a rising curve, a share is a whole being split, a race is bars changing places.
- The subject fills the frame: about 80% of the width and 60 to 70% of the height, sized by arithmetic; labels small beside it. No step numbers, corner tags or progress bars.
- The default look to avoid: dark navy ground, one glowing accent, a small diagram in the middle, a big number over a column of identical bars.
- In a ranking over time, slow down when the lead changes and name it on screen as it happens.
- **Loop position:** define the look (3, 4, 5), write source (1, 2), judge (`measure.layout` for the 80% rule).
- **Does not transfer.** Remotion calls; use our page timeline. Bar-race rank interpolation is in their file, not read in full.

**From iart-ai/motion-skills `animated-infographic` (MIT).**
- Not verified: stagger and counter values not read.
- **What it teaches.** Design the finished static frame first and approve it as a still (`web.snapshot`); the reveal order then follows the visual hierarchy (largest first), with a stagger cascade, icons that pop, numbers that count up and settle, and connectors drawn last. **Loop position:** define the look (the still), then add complexity (motion).
