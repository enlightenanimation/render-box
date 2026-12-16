# Explain a process by filming a live simulation

Method · `method:explain-a-process-by-filming-a-live-simulation`

Science explainer built as a real-time simulation that is filmed while it runs, escalating its parameters, instead of slides or illustrated cards.

- Source: https://github.com/yihui-dev/awesome-opus5-5-videos/blob/92aee2f586ac0715cb3cbcb6384834f98a33383d/prompts/egeberkina-949521.md
- First published 2026-09-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/yihui-dev/awesome-opus5-5-videos)
- Also called: interactive sandbox video, not a slideshow, simulation explainer

## When to use

Explaining a physical or biological process (earthquake, engine, disease) in a short video.

## Decide

Model the mechanism and let the camera watch it change, rather than drawing static diagrams.

## Inputs

The process stages, the quantities that build up, the visible signals (stress, waves, flow).

## Method

Build a cross-section scene with the governing state; script a camera path while parameters ramp (stress builds, release, propagation); overlay live instruments (gauges, seismograph) driven by the simulation; capture deterministically.

## Expected artifact

A 60 s video that is visibly a running model.

## Check

Instruments read values from the simulation state at each frame; the causal order in picture matches the process order.

## Failure clue

Animations faked with tweened illustrations contradict the stated mechanism.

## Provenance

github.com/yihui-dev/awesome-opus5-5-videos@92aee2f5 prompts/ (tectonic earthquake sandbox, turbofan and engine teardown prompts)

## Links

- part of [awesome-opus5-5-videos](../repo/yihui-dev--awesome-opus5-5-videos.md) (`repo:yihui-dev/awesome-opus5-5-videos`): method:explain-a-process-by-filming-a-live-simulation provenance names 'yihui dev awesome opus5 5 videos'
