# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Write the finding as the title first. Otherwise: a figure that shows data and says nothing.
- Give each colour one meaning. Otherwise: a rainbow the reader must decode.
- Label directly beside the mark. Otherwise: a legend the eye has to travel to.
- Start bars at zero and keep scales equal across panels. Otherwise: a figure that misleads.
- Keep text as text in the SVG and measure it. Otherwise: overlaps and clipped labels found after printing.
- Approve the still before animating. Otherwise: motion hiding a weak figure.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From iart-ai/motion-skills, animated-infographic/SKILL.md (MIT).**
- Design the static frame first: every icon, number and label in its final place before any motion. Motion only decides when each appears.
- One central insight and 3 to 5 supporting points; more than five competing elements reads as noise.
- One loud thing at a time: never count two numbers at once. Hold each number about half a second before the next item starts.
- Stagger siblings by 6 to 10 frames (above about 15 it drags) with one entrance curve for all.
- Counting numbers: ease the value, round before formatting, and use tabular figures so the layout does not jitter.
- Draw a connector in the gap after its source appears and before its target, so the line leads the eye.
- checked: ops ok (`web.snapshot` for the still, `web.capture` for the build-on) · names: CSS `tabular-nums` is standard · licence read (MIT)

**From charlie947/motion-graphics-skills, animated-chart/SKILL.md (MIT).**
- Ask for the title, the labels, the exact values, and whether they are real results or samples. Sample data carries an "Illustrative data" label on the figure.
- Never round, reformat or add a number.
- checked: ops none named · licence read (MIT)

**From zlh-428/naruto-skills, infographic/SKILL.md (Apache-2.0; rules section read).**
- No new information: nothing on the figure that is not in the source. Statistics and quotes are copied exactly.
- Choose the layout from the content's shape (A against B, sequence, hierarchy, hub and spokes) before choosing a look.
- checked: ops none named · licence read (Apache-2.0)

**From markdown-viewer/skills, documd-visuals/SKILL.md (CC BY 4.0: cited, restated).**
- Every figure answers one question; state the reading in words beside it.
- Pick one theme and take every colour from it: charts use its categorical ramp in order, cards one accent plus neutrals. A hand-picked hex is a defect.
- Charts carry their data inline, so the figure can be rebuilt from its own source.
- checked: ops none named · licence read (CC BY 4.0)
- AntV Infographic draws after the script runs: a snapshot at 0 can catch an empty container. Snapshot at 1 s or later and check every label with `measure.layout`. The page must declare `<meta charset="utf-8">`: without it Chrome read the build as Latin-1 and stopped at a syntax error (farm, 14 Dec 2026). (Source: reading its README, 14 Dec 2026; not yet run here.)
- Make Vizzu's last animation state the approved still. Otherwise: the film ends on a chart nobody checked.
