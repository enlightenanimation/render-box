# Lessons: render-pipeline-anime-studio

When a round of this pipeline fails its check, write the cause here as one rule an agent can follow, with the cut
and the date. A rule that keeps recurring becomes a check in `cel_check.py` or a line in a stage file; prune each
release. One line each: the rule, then why, then where it was learned.

## Rules

- Never make in-betweens with a frame interpolator; draw them from matched key paths by the chart's spacing. Why: an
  interpolator smooths the sheet's timing and smears line. Learned from the anime style lessons, 14 Dec 2026.
- Check colours on flat cels, before photography adds glow and blur. Why: a blurred frame can never lock to the
  palette. Learned writing this skill, 14 Dec 2026.
