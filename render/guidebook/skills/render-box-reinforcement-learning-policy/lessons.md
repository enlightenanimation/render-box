# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Reward the judged quantity, bounded, on normalised observations, with a search step sized to the gains the task needs. Otherwise: a cart-pole trained on 1 - angle^2 with raw states and step 0.5 plateaued at tip rms 0.045 m against 0.03; on the tip gap with a bounded reward, normalised states and step 5 it reached 0.0287 to 0.0288 over three seeds, against the regulator's linear floor of 0.027 (cloud cell policy, 14 Dec 2026).

## Common failures and their fixes

- Reward that pays for standing still.
- Success judged from the curve, never replayed.
- Observations the robot cannot measure.
- Action scale too large (explodes) or control rate equal to the physics rate.
- One seed.
- Training and evaluating on the same engine only.
- Episode timeouts treated as failures (bootstrap on time-outs).
- A model that was unstable before training began.
