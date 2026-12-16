# Build a video reasoning task with a counterfactual reference

Method · `method:build-a-video-reasoning-task-with-a-counterfactual-reference`

Turn a visual task into a video-in, video-out dataset: define input, instruction, correct target, invariants and failures; for reference tasks prove a changed reference changes the answer.

- Source: https://github.com/hokindeng/omni-reason/blob/1bd15db51f69e215bd903d4873ffe41cc9b9bf03/pipelines/templates/skills/build-omni-reason-task/SKILL.md
- First published 2026-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/hokindeng/omni-reason)
- Also called: RV2V, TV2V, task scaffold, video reasoning task, video-to-video dataset

## When to use

You need training or evaluation samples where a model must answer by producing a video.

## Decide

Use text+video when the instruction alone fixes the answer; add a separate reference only when it carries information that changes the correct target.

## Inputs

Task definition (input, instruction, target, invariants, failure cases); authorized source media or a procedural generator; a seed per sample.

## Method

Scaffold the task, keep definition, configuration, sample builder and semantic check consistent; declare all input media before the first run; plan, generate a small batch, run validate-only; inspect decoded frames, including deliberate wrong outputs and an alternate reference; extend the unchanged config so earlier samples stay fixed (new output folder for any code, input or encoder change); export and read back elsewhere.

## Expected artifact

A folder of samples (input, optional reference, target video, prompt, metadata) plus a preview page and an export that reads back.

## Check

Semantic check reads decoded media, not generator labels; negative controls fail; swapping the reference flips the expected target; re-validation of the extracted export passes.

## Failure clue

Checks that only read metadata; reference that does not change the answer; earlier samples silently regenerated after a config change.

## Provenance

hokindeng/omni-reason pipelines/templates/skills/build-omni-reason-task/SKILL.md and pipelines/templates/README.md

## Links

- part of [Omni-Reason](../repo/hokindeng--omni-reason.md) (`repo:hokindeng/omni-reason`): method:build-a-video-reasoning-task-with-a-counterfactual-reference provenance names 'hokindeng omni reason'
- uses [MP4](../format/mp4.md) (`format:mp4`): read in hokindeng/omni-reason at 1bd15db51f69: assets/examples/README.md names 'mp4'

## Linked from

- [Core-definition video task judge](../verifier/core-definition-video-task-judge.md) (`verifier:core-definition-video-task-judge`) verifies this
- [Rigid convex penetration-depth screen](../verifier/rigid-convex-penetration-depth-screen.md) (`verifier:rigid-convex-penetration-depth-screen`) verifies this
