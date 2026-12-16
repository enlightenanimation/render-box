# Show an app working with a live HTML demo instead of a recording

Method · `method:html-demo`

Draw an app's UI step by step in HTML on a fixed 1200x750 stage scaled by CSS, where every frame is a pure function View(t) of one clock, with a scripted human-like pointer and labels and pictures from the real app.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/html-demo/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: View(t), deterministic ui animation, html demo

## When to use

A page or film needs a crisp product demo that stays sharp at any size.

## Decide

One believable example subject everywhere; gather real UI references before drawing.

## Inputs

Screenshots, docs recordings (frames via ffmpeg), app source.

## Method

Pick one example; collect references and list states; build components; write View(t); script the pointer (arrive 0.3-0.6 s before a click, press 0.15-0.2 s, glide 0.5-0.9 s); scale the stage.

## Expected artifact

An HTML demo window that plays deterministically.

## Check

Any t renders the same frame; UI matches reference screenshots.

## Failure clue

Drawn UI differing from the real app; pointer moving robotically.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/html-demo/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:html-demo provenance names 'mengto skills'
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): method:html-demo inputs names 'ffmpeg'
