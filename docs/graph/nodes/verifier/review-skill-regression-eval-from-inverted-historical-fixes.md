# Review-skill regression eval built from inverted historical fixes

Verifier · `verifier:review-skill-regression-eval-from-inverted-historical-fixes`

Cases re-inject real historical bugs as diffs, strip hint comments, run a fresh agent per case in a sandbox without git history, and grade deterministically; a clean control must yield no findings.

- Source: https://github.com/xyz-tools/gcode-preview/blob/15239a1c525770bf7b8fa479d554e75db0a4952f/evals/
- Also called: agent regression test, skill eval

## Links

- part of [gcode-preview](../repo/xyz-tools--gcode-preview.md) (`repo:xyz-tools/gcode-preview`)
- verifies [Review a change against the mistake classes the repository already paid for](../method/review-a-diff-against-the-repos-already-paid-for-mistake-classes.md) (`method:review-a-diff-against-the-repos-already-paid-for-mistake-classes`)

## Linked from

- [Review a change against the mistake classes the repository already paid for](../method/review-a-diff-against-the-repos-already-paid-for-mistake-classes.md) (`method:review-a-diff-against-the-repos-already-paid-for-mistake-classes`) uses this
