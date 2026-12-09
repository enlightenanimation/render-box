# Core-definition video task judge

Verifier · `verifier:core-definition-video-task-judge`

A model judge scores a generated answer video against the task's short Core definition: pass, fail, or insufficient evidence; ground truth is optional evidence and resampling differences are exempt.

- Source: https://github.com/hokindeng/omni-reason/blob/1bd15db51f69e215bd903d4873ffe41cc9b9bf03/benchmark/judge/instructions.txt
- Also called: GPT-as-Judge, VLM judge, task core, video judge
- 'vlm judge' also names, in rank order: `verifier:viescore`

## Links

- part of [Omni-Reason](../repo/hokindeng--omni-reason.md) (`repo:hokindeng/omni-reason`): verifier:core-definition-video-task-judge locator names 'hokindeng omni reason'
- verifies [MP4](../format/mp4.md) (`format:mp4`): read in hokindeng/omni-reason at 1bd15db51f69: benchmark/judge/instructions.txt names 'mp4'
- verifies [Build a video reasoning task with a counterfactual reference](../method/build-a-video-reasoning-task-with-a-counterfactual-reference.md) (`method:build-a-video-reasoning-task-with-a-counterfactual-reference`): read in hokindeng/omni-reason at 1bd15db51f69: benchmark/judge/README.md, benchmark/judge/instructions.txt, benchmark/judge/plugins/core/pyproject.toml and 7 more

## Linked from

- [Omni-Reason-Bench fixed splits and coverage](omni-reason-bench-fixed-splits-and-coverage.md) (`verifier:omni-reason-bench-fixed-splits-and-coverage`) uses this
