# Hill-climb kernels behind a parity gate

Method · `method:hill-climb-kernels-behind-a-parity-gate`

Let an agent repeatedly modify a geometry kernel, compile, benchmark on fixed cases, keep the change only if outputs stay valid and the score improves, and stop after a plateau.

- Source: https://github.com/wrong-nebula/forma/blob/ef4024e5ae314b951fd5aa147f6e85c9084e0f64/notebooks/sculta_autoresearch_colab.ipynb
- First published 2026-12-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/wrong-nebula/sculta)
- Also called: hill climbing, keep or revert, optimization loop
- 'hill climbing' also names, in rank order: `method:run-an-autonomous-experiment-loop-against-a-frozen-benchmark-script`

## When to use

A deterministic kernel (UV unwrap, remesh) has a measurable quality or speed score.

## Decide

Strict validity gates (watertight, no non-manifold, no inverted UVs, UVs in range) before any score comparison; stop after N rounds without improvement.

## Inputs

Kernel source, fixed benchmark meshes, score function, plateau count.

## Method

Propose a change, compile, run the benchmark, check the gates, keep if better else revert, record every round.

## Expected artifact

A kernel version with a better score and a log of attempts.

## Check

Gates pass on all benchmark meshes; score improvement reproduces.

## Failure clue

Score gains that break a gate on one mesh; overfitting to the benchmark set.

## Provenance

wrong-nebula/forma notebooks/sculta_autoresearch_colab.ipynb; docs/AUTORESEARCH_HILLCLIMB.md

## Links

- part of [Forma](../repo/wrong-nebula--forma.md) (`repo:wrong-nebula/forma`): method:hill-climb-kernels-behind-a-parity-gate provenance names 'wrong nebula forma'

## Linked from

- [Sculta reference mesh benchmark](../verifier/sculta-reference-mesh-benchmark.md) (`verifier:sculta-reference-mesh-benchmark`) verifies this
