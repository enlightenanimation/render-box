# Lessons

These rules come from published practice and from reading the tools; the take named last was run through the judge. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Move each part along its own assembly axis, in the order it is fitted. Otherwise: everything flies from the centre at once; the viewer cannot read the sequence.
- Check overlap at every key, not only the ends. Otherwise: a part passes through another mid-move and the film shows an impossible assembly.
- Stagger only after checking every key: with eased, staggered starts a later part on a shorter path can catch the part ahead of it. Otherwise: overlaps mid-move that the end-pose check (`end_overlaps`) never sees; the first take, stagger 0.3 on one axis, overlapped in frames 10 to 17 and passed with stagger 0.
- Return to the assembled pose exactly. Otherwise: a part ends a millimetre off and the loop jumps. Source: https://docs.blender.org/manual/en/latest/animation/keyframes/introduction.html
- Give a mated part its move relative to its parent, not from the centre. Otherwise: with staggered starts a gear and its shaft move at different times and the gear drifts off the axis mid-move; with mates the test's gear stayed on its shaft's axis to under 1e-9 at every frame, and without them it drifted more than 0.1. Source: https://grail.cs.washington.edu/projects/exview3D
- Read contact from both parts' triangles. Otherwise: a large face of the base has centres far from a small part's and the pair reads as not touching; the first take missed a lid on its base that way.
- A part shut on every side has no free line; fail and ask for an axis instead of choosing one. Otherwise: a core moves through its case.
