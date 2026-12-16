# Lessons: render-pipeline-stop-motion

When a round of this pipeline fails its check, write the cause here as one rule an agent can follow, with the shot
and the date. A rule that keeps recurring becomes a check in `stop_check.py` or a line in a stage file; prune each
release. One line each: the rule, then why, then where it was learned.

## Rules

- Never retime stepped motion with a frame interpolator; space the poses again. Why: interpolation turns poses into
  float. Learned from practitioner practice, 14 Dec 2026.
