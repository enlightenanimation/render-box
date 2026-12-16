# Template a code-video prompt as inputs, direction, structure and build blocks

Method · `method:template-a-code-video-prompt-as-inputs-direction-structure-build`

Reusable video prompt that first asks the user for named variables, then gives direction, a beat-by-beat structure and build rules in numbers rather than adjectives.

- Source: https://github.com/yihui-dev/awesome-opus5-5-videos/blob/92aee2f586ac0715cb3cbcb6384834f98a33383d/prompts/0xnicc0-516612.md
- First published 2026-09-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/yihui-dev/awesome-opus5-5-videos)
- Also called: ask me for template, inputs block prompt, reusable motion prompt

## When to use

A video prompt will be reused for many brands or products, or shared as a template.

## Decide

Separate what varies (assets, names, colours, track) from what is fixed (direction, timing, build rules); state values as hex codes, seconds, BPM and damping, never adjectives.

## Inputs

Brand name, accent colour, logo, a licensed track with known BPM, product UI states.

## Method

Open with an inputs block listing each asset the model must ask for; then a direction block (look, banned moves); a structure block counting beats and saying what happens on each; a build block (one HTML file, draw inside seek(t), spring maths, render path). Fill the inputs, then run.

## Expected artifact

A filled prompt plus the rendered MP4 whose cuts land on the stated beats.

## Check

Every variable in the inputs block is used in the output; the event count matches the beat count; no banned move appears.

## Failure clue

Model invents brand facts or a track because the inputs block was skipped; adjectives produce generic template motion.

## Provenance

github.com/yihui-dev/awesome-opus5-5-videos@92aee2f5 prompts/ (e.g. product-launch, UI-morph and keynote templates)

## Links

- part of [awesome-opus5-5-videos](../repo/yihui-dev--awesome-opus5-5-videos.md) (`repo:yihui-dev/awesome-opus5-5-videos`): method:template-a-code-video-prompt-as-inputs-direction-structure-build provenance names 'yihui dev awesome opus5 5 videos'
