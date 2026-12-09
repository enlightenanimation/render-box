# Review-skill regression eval built from inverted historical fixes

Verifier · `verifier:review-skill-regression-eval-from-inverted-historical-fixes`

Cases re-inject real historical bugs as diffs, strip hint comments, run a fresh agent per case in a sandbox without git history, and grade deterministically; a clean control must yield no findings.

- Source: https://github.com/xyz-tools/gcode-preview/blob/15239a1c525770bf7b8fa479d554e75db0a4952f/evals/README.md
- Also called: agent regression test, skill eval
- 'skill eval' also names, in rank order: `verifier:skill-lift-with-and-without-the-skill`, `verifier:written-expectations-film-evals`, `verifier:skill-trigger-eval-with-distractor-crowd-and-sealed-holdouts`, `verifier:skill-with-without-lift`, `method:benchmark-a-skill-as-prompt-pack-and-in-the-real-harness`

## Links

- part of [gcode-preview](../repo/xyz-tools--gcode-preview.md) (`repo:xyz-tools/gcode-preview`): verifier:review-skill-regression-eval-from-inverted-historical-fixes locator names 'xyz tools gcode preview'
- verifies [Review a change against the mistake classes the repository already paid for](../method/review-a-diff-against-the-repos-already-paid-for-mistake-classes.md) (`method:review-a-diff-against-the-repos-already-paid-for-mistake-classes`): read in xyz-tools/gcode-preview at 15239a1c5257: evals/README.md names 'lessons learned'

## Linked from

- [Review a change against the mistake classes the repository already paid for](../method/review-a-diff-against-the-repos-already-paid-for-mistake-classes.md) (`method:review-a-diff-against-the-repos-already-paid-for-mistake-classes`) uses this
