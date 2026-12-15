# Morph one UI shape through every state without cuts

Method · `method:morph-one-ui-shape-through-every-state-without-cuts`

Product motion where a single element changes size, radius and colour to become each UI state in turn, triggered by cursor clicks, with no cuts or crossfades.

- Source: https://github.com/yihui-dev/awesome-opus5-5-videos/blob/92aee2f586ac0715cb3cbcb6384834f98a33383d/prompts/0xnicc0-516612.md
- First published 2026-09-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/yihui-dev/awesome-opus5-5-videos)
- Also called: continuous take product motion, one shape never cut, ui morph showreel

## When to use

A short product or showreel film must show 8-12 UI states and feel crafted rather than templated.

## Decide

Carry the story on one persistent element instead of scene changes; spend the cut budget at zero.

## Inputs

An ordered list of UI states (button, loader, slider, toast...), canvas and accent colours, a track around 120 BPM.

## Method

Model each state as target geometry for the same element; on each beat a cursor clicks and the element springs (slight overshoot) to the next target; zoom the camera so each state fills the frame; end on the first state so it loops.

## Expected artifact

A looping 15-30 s film with one element visible throughout.

## Check

Frame-step the render: the element never disappears, no crossfade frames exist, and each transition starts on a beat time.

## Failure clue

Hard pops where a state is swapped for a new element; bouncy easing reads as a template.

## Provenance

github.com/yihui-dev/awesome-opus5-5-videos@92aee2f5 prompts/ (8-12 UI states template, product-launch one-take prompts)

## Links

- part of [awesome-opus5-5-videos](../repo/yihui-dev--awesome-opus5-5-videos.md) (`repo:yihui-dev/awesome-opus5-5-videos`): method:morph-one-ui-shape-through-every-state-without-cuts provenance names 'yihui dev awesome opus5 5 videos'
