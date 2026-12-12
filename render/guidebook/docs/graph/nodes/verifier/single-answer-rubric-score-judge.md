# Single-answer rubric score judge

Verifier · `verifier:single-answer-rubric-score-judge`

A judge scores one answer on named dimensions or a numeric scale with a critique first (AlignBench, MT-Bench-101 multi-turn, RPC-Bench characteristics, GEMBA 0-100 translation), giving absolute scores when no pairwise baseline exists.

- Source: https://github.com/open-compass/opencompass/blob/1c373835e256ad7e8ae88018ec44de166eb55569/docs/en/evaluation/subjective_evaluation.md
- Also called: AlignBench, GEMBA, MT-Bench-101, critique then score

## Links

- alternative to [Judge two answers pairwise after the judge writes its own](../method/judge-two-answers-pairwise-after-the-judge-writes-its-own.md) (`method:judge-two-answers-pairwise-after-the-judge-writes-its-own`): absolute rubric scores instead of pairwise preference
- part of [OpenCompass](../repo/open-compass--opencompass.md) (`repo:open-compass/opencompass`): read in open-compass/opencompass at 1c373835e256: opencompass/configs/datasets/rpcbench/rpcbench_open_llmjudge_rawprompt_gen.py
