# Shadow-run a new VLM judge before promoting it

Method · `method:shadow-run-a-new-vlm-judge-before-promoting-it`

Introduce a new vision-language quality judge by logging its verdicts beside the current judge, evaluating against labelled past decisions, and promoting only where it measurably wins.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/incomplete/859-nvidia-09-cosmos-reason-forge-judge.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: judge promotion by eval, shadow mode judge, vlm gate rollout

## When to use

Replacing or adding an automated visual quality gate.

## Decide

Promote per failure class or overall only on better agreement and reject precision; keep the old judge as fallback.

## Inputs

Multi-view renders; >=100 labelled gate decisions; fixed issue list.

## Method

Define structured verdict schema (plausible, issues from a fixed list, prompt match, confidence); strip reasoning from storage; run in shadow logging both; compute agreement, reject precision and latency; review disagreements with renders; promote behind a flag.

## Expected artifact

An eval report and a disagreement view.

## Check

Promotion decision matches the eval numbers.

## Failure clue

New judge rejects valid models in a class the eval never covered.

## Provenance

nirholas/three.ws@3c76d24 prompts/incomplete/859-nvidia-09-cosmos-reason-forge-judge.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:shadow-run-a-new-vlm-judge-before-promoting-it provenance names 'nirholas three ws'

## Linked from

- [Multi-view physical plausibility VLM judge](../verifier/multiview-physical-plausibility-vlm-judge.md) (`verifier:multiview-physical-plausibility-vlm-judge`) verifies this
