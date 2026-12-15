# Lessons: render-pipeline-cut-out-2d

When a round of this pipeline fails its check, write the cause here as one rule an agent can follow, with the shot
and the date. A rule that keeps recurring becomes a check in `cut_check.py` or a line in a stage file; prune each
release. One line each: the rule, then why, then where it was learned.

## Rules

- Turn a puppet by a view swap on a cut or after an anticipation, never by squeezing a front drawing sideways. Why:
  the squeezed drawing reads as a sliver, then nothing, and reviewers take it for a mistake. Learned from
  practitioner practice, 14 Dec 2026.
- Check a rest pose against its drawing pixel for pixel before animating. Why: a part shifted at rest drifts in every
  pose after it. Learned from practitioner practice, 14 Dec 2026.
- Lip sync from the script's words placed on the take, not from a recogniser's transcript. Why: a misheard word gives
  the wrong mouth and cannot be fixed downstream. Learned from the operation's own contract, 14 Dec 2026.
- Key a drawn mouth sheet as sprites from `face.visemes`' frame table, not through `jawOpen` thresholds. Why: the
  closed shapes for M, B, P and teeth have no jaw opening and showed the rest mouth for 62% of the words. Learned
  from this skill's proof piece, 14 Dec 2026.
- Prove joints by limits in animation, holes in the stress poses. Why: an arm raised beside the head enclosed 2,000
  pixels of background that the hole check read as a tear. Learned from this skill's proof piece, 14 Dec 2026.
- Bake sparse keys to every frame before `motion.step`. Why: stepping sparse keys left the render moving on ones.
  Learned from this skill's proof piece, 14 Dec 2026.
- Write a child part's `limits` in screen angles, the range its stress poses covered with the parents turned. Why:
  limits set in the part's own angle failed `cut_check.py limits` on a raised arm (forearm -180 against -150).
  Learned from this skill's proof piece, 14 Dec 2026.
- Close the mouth after the last word. Why: the viseme table ends on the last word's shape and the mouth held it
  through the closing silence; `cut_check.py mouth-keys` now keys rest after the table. Learned from this skill's
  proof piece, 14 Dec 2026.
