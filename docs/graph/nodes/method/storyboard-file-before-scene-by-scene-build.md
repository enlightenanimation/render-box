# Write a storyboard file before building scene by scene

Method · `method:storyboard-file-before-scene-by-scene-build`

Make the model write a storyboard document (time, picture, on-screen text, transition per scene) for approval, then build and render one scene at a time.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/plugins/spec/examples/create-video-storyboard/SKILL.md
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: plan then build video, scene by scene remotion, storyboard.md first

## When to use

A minute-plus explainer or film from a script, where rework of the whole is costly.

## Decide

Lock structure in a cheap text artifact before any rendering.

## Inputs

Script or source text, style direction, voice (TTS) choice.

## Method

Ask for a plan; have the model write STORYBOARD.md listing each scene with time range, visuals, text and transition; approve; implement scenes one by one in the engine; render and review each before the next.

## Expected artifact

An approved storyboard file and per-scene renders.

## Check

Scene durations in the storyboard sum to the target length; each rendered scene matches its storyboard row.

## Failure clue

Scenes drift from the agreed script when the model builds without a written plan.

## Provenance

github.com/yihui-dev/awesome-opus5-5-videos@92aee2f5 prompts/ (Kurzgesagt-style Remotion workflow and storyboard-led prompts)

## Links

- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): graph-locators.json: definition read in nexu-io/open-design at cfd8c4fa3a1eafcbc229808d1c55dd8de086924b, plugins/spec/examples/create-video-storyboard/SKILL.md
- part of [awesome-opus5-5-videos](../repo/yihui-dev--awesome-opus5-5-videos.md) (`repo:yihui-dev/awesome-opus5-5-videos`): method:storyboard-file-before-scene-by-scene-build provenance names 'yihui dev awesome opus5 5 videos'
- uses [Remotion](../tool/remotion.md) (`tool:remotion`): method:storyboard-file-before-scene-by-scene-build provenance names 'remotion'
