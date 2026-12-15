# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Render five or six extreme records first and fix the template until all pass. Otherwise: running the whole batch before testing worst cases. Source: https://www.youtube.com/watch?v=deg8bOoziaE
- Measure text before render, set a floor size and a rule for what is cut. Otherwise: letting text overflow on long names. Source: https://www.remotion.dev/success-stories/archive
- Send records as items of one call or calls started together; each takes its own machine. Otherwise: rendering records one call after another.
- Run `media.verify` on every output and review a contact sheet of the extremes. Otherwise: trusting that every output decoded.
- Only declared slots change; everything else is fixed in the template. Otherwise: varying design by record. Source: https://videohive.net/category/after-effects-project-files

## Common failures and their fixes

- Text overflow on real data. Fix: validate lengths, measure text, test extremes before the run.
- Empty states look broken. Fix: every optional field has a designed fallback scene or is skipped cleanly.
- One bad record stops the batch. Fix: per-record isolation and a failures list.
- Cost discovered after the run. Fix: time five outputs, multiply, quote.
- Faces cropped out of photos. Fix: crop around detected faces or the image centre of mass.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From iart-ai/motion-skills `chart-animation`, batch section (MIT).**
- **What it teaches.** One design, many datasets: the data is an input to the page, never a constant in it; colours, fonts and layout live in one theme object so fifty outputs stay on brand and only the numbers change; render once per data file, output named after the file; validate each data file before rendering.
- **Mapping.** One page in the world state plus one JSON per variant; one `web.capture` per variant with the JSON as a parameter; `media.verify` on each; `measure.layout` on the variant with the longest strings first. **Loop position:** write source, render.
