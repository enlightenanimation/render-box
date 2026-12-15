# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Fix the range from the whole run and print it. Otherwise: autoscaling colour per frame.
- Generate captions and film_facts.json from the same arrays as the picture. Otherwise: typing numbers into captions.
- Save more frames from the run; label any interpolation. Otherwise: smoothing with `video.interpolate` and calling it simulation.
- The film shows the verified run; a clearer case is a new verified run. Otherwise: re-running with nicer parameters for the film.
- The skill forbids it; ask, or keep Manim to inserts over a rendered shot. Otherwise: using Manim full-frame without a decision.

## Common failures and their fixes

- Colour range autoscaled per frame: decay becomes invisible.
- Rainbow map: false boundaries, unreadable to colour-blind viewers.
- No clock or factor: viewers assume real time.
- Sizes exaggerated without saying so (atoms, planets, deformations).
- Frames interpolated between saved states and presented as simulation.
- A prettier re-run with different parameters replaces the verified run.
- Numbers typed into a caption by hand drift from the data.
- `manim.render` used full-frame against the skill's rule (see Not verified).

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From K-Dense-AI/scientific-agent-skills/skills/scientific-visualization/SKILL.md (MIT).**
- **Teaches what we lack:** honesty rules written as refusals.
- Never alter, hide or selectively enhance data to make a picture better; keep the raw table, exclusions, bins, smoothing and seeds with the film.
- Missing values get their own colour (grey), never interpolated across silently.
- No upsampling presented as detail; no axis or double-axis choice made to exaggerate.
- An interactive view does not replace labels and a static fallback.
- ```python
- cmap = mpl.colormaps["RdBu_r"].with_extremes(bad="#777777")
- ```
- **Does not transfer:** journal size and format tables.
- checked: 13 Dec 2026 against 1 file of K-Dense-AI/scientific-agent-skills held on disk (15474 characters); its licence was read as MIT when pulled; the terms of the note were matched against that text by script.

**From K-Dense-AI/scientific-agent-skills/skills/uncertainty-and-units/SKILL.md (MIT).**
- **Teaches what we lack:** how a number reaches the screen with its unit.
- Units are attached where data enters and removed only where text is drawn; conversions happen at function edges.
- A dimensionally right answer still gets a magnitude check before it is shown.
- A quoted value carries its uncertainty and how it was obtained.
- **Agent loop:** a film_facts json operation (not built) stores value, unit and source for each on-screen number; the label drawer reads only that file, so the picture cannot disagree with the run.
- **Does not transfer:** formal uncertainty budgets for laboratory measurement.
- checked: 13 Dec 2026 against 1 file of K-Dense-AI/scientific-agent-skills held on disk (21676 characters); its licence was read as MIT when pulled; the terms of the note were matched against that text by script.

**From K-Dense-AI/scientific-agents/scientific-agents/computational-physicist/skills/computational-physicist/SKILL.md (MIT).**
- **Teaches what we lack:** the order of proof before a run is worth filming.
- 1. Conservation (energy, mass, momentum) to a stated drift.
- 2. Convergence: halve the step and the cell, show the answer moves less each time.
- 3. A known solution reproduced.
- Only then film it, and put the smallest of these facts in the end card.
- **Agent loop:** gate between the solver op and `blender.render` or `manim.render`.
- **Does not transfer:** cluster scheduling and parallel-scaling advice.
- checked: 13 Dec 2026 against 1 file of K-Dense-AI/scientific-agents held on disk (21716 characters); its licence was read as MIT when pulled; the terms of the note were matched against that text by script.
