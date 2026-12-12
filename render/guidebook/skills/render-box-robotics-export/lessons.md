# Lessons

When an exported task fails ALE's own `ale lint` or `ale validate`, or a verifier scores a run wrongly, add one line
below as a rule, its reason and the check that taught it. Keep only rules that still hold, and prune the list at each
release.

## Rules

- Run the physics check on every hidden instance before export: an instance that explodes scores the simulator, not
  the agent (the robotics plan, 10 Dec 2026).
- Never put a rendered answer in `visible/`: an X-Ray overlay or a solved pose is the ground truth in another form,
  and lint only catches byte-equal copies and hidden path names.
