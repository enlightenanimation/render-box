# CodeVQA: answer questions from the rendered SVG

Verifier · `verifier:codevqa-answer-questions-from-the-rendered-svg`

A model rewrites an image as SVG; the SVG is rendered and a policy model answers the benchmark question (MMMU, CV-Bench, MM-Vet) from the render alone, so accuracy measures how much meaning the code kept.

- Source: https://github.com/csu-jpg/vcode/blob/7cc81a8c9a14feafaf24a8d57b6f64e49fee0a0a/README.md
- Also called: codevqa, image to svg benchmark, svg fidelity eval

## Links

- part of [VCode](../repo/csu-jpg--vcode.md) (`repo:csu-jpg/vcode`): read in csu-jpg/vcode at 7cc81a8c9a14: evaluation/cv-bench/eval/ade/ade_eval.py, evaluation/cv-bench/eval/ade/ade_test.py, evaluation/cv-bench/eval/ade/api_eval_new.py
- verifies [SVG](../format/svg.md) (`format:svg`): verifier:codevqa-answer-questions-from-the-rendered-svg summary names 'svg'
