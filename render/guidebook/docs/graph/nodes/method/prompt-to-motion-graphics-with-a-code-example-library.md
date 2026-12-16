# Prompt to motion graphics with a code example library

Method · `method:prompt-to-motion-graphics-with-a-code-example-library`

Give the model a fixed framework system prompt plus a library of example prompts paired with working composition code, then ask it to write one composition from a new prompt.

- Source: https://github.com/remotion-dev/remotion/blob/890e728285d75657a411bc45994958a0026c0dd4/packages/template-prompt-to-motion-graphics/README.md
- First published 2020-06-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/remotion-dev/remotion)
- Also called: llm writes react video, prompt to video, remotion system prompt, text to motion graphics

## When to use

An LLM must write a short animated graphic (chart, counter, typewriter, chat bubbles) as code.

## Decide

Constrain to one composition with fixed defaults (1920x1080, 30 fps) and frame-driven animation; pick the nearest example as a shot.

## Inputs

User prompt; data if any; the example library.

## Method

Load the system prompt (project structure, composition defaults, media tags, frame hook); select one or two example prompt/code pairs close to the request; generate one component; render a still at key frames, then the video.

## Expected artifact

One composition file that renders headless.

## Check

Render stills at start, middle and end; check text overlap and flicker; confirm data values appear.

## Failure clue

Animation driven by timers instead of the frame; overlapping labels; values not matching the data.

## Provenance

remotion-dev/remotion packages/docs/static/system-prompt.txt; packages/template-prompt-to-motion-graphics/src/examples/

## Links

- part of [Remotion](../repo/remotion-dev--remotion.md) (`repo:remotion-dev/remotion`): method:prompt-to-motion-graphics-with-a-code-example-library provenance names 'remotion dev remotion'
- uses [Remotion](../tool/remotion.md) (`tool:remotion`): method:prompt-to-motion-graphics-with-a-code-example-library provenance names 'remotion'
