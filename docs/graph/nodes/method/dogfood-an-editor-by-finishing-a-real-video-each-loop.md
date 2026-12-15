# Dogfood an editor by finishing a real video each loop

Method · `method:dogfood-an-editor-by-finishing-a-real-video-each-loop`

Improve a video tool by continuing one real editing project through its UI, capturing a reproduction and baseline for each problem before fixing and re-verifying in the UI.

- Source: https://github.com/remotion-dev/remotion/blob/890e728285d75657a411bc45994958a0026c0dd4/.agents/skills/studio-loop/SKILL.md
- First published 2020-06-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/remotion-dev/remotion)
- Also called: dogfooding loop, editor QA, studio loop

## When to use

Ongoing quality work on an editor or render UI.

## Decide

Use the product before reading its code; vary the next task to cover common workflows.

## Inputs

The editor running locally, a real project, a browser automation path.

## Method

Resume the same project; perform real edits (import, trim, text, motion, audio, render); when a problem appears record the interaction, expected result and a performance baseline; fix; re-check the persisted source and exported video; report gaps when UI verification is blocked.

## Expected artifact

Fix commits each tied to a reproduction, plus an exported video from the project.

## Check

Rerun the captured interaction and compare with baseline; review the rendered export.

## Failure clue

Fixes verified only by reading code or a successful request; a new demo started each loop.

## Provenance

remotion-dev/remotion .agents/skills/studio-loop/SKILL.md

## Links

- alternative to [Dogfood a web app with exploratory passes and evidence per issue](exploratory-dogfood-qa-with-evidence.md) (`method:exploratory-dogfood-qa-with-evidence`): this one keeps a single real video project as the driver across iterations
- part of [Remotion](../repo/remotion-dev--remotion.md) (`repo:remotion-dev/remotion`): method:dogfood-an-editor-by-finishing-a-real-video-each-loop provenance names 'remotion dev remotion'
