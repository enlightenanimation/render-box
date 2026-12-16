# Clone a reference clip's style into a validated render template

Method · `method:clone-a-reference-clip-style-into-a-validated-render-template`

Reverse a reference short's layout, captions and motion into a deterministic, offline template package that conforms to a template contract, passes security and contract checks, and installs without changing the host app.

- Source: https://github.com/zhouxiaoka/autoclip/blob/0fb3958f5f87abd002d90c5cd68804e90acc439d/skills/template-cloner/SKILL.md
- First published 2025-07-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/zhouxiaoka/autoclip)
- Also called: caption template, clone video style, template cloner

## When to use

A user shares a viral clip or screenshots and wants new clips in the same style.

## Decide

Express the style as a declarative template that renders from data; refuse network or non-deterministic code in it.

## Inputs

Reference video or screenshots, template contract, sample data.

## Method

Extract frames into a contact sheet and read layout, fonts, colours, caption placement and motion. Write the template against the contract's data hook. Run the contract and security validator. Render sample data and compare with the reference frames. Install or package it.

## Expected artifact

A template package the clipping app renders offline.

## Check

Validator passes; sample render side by side with reference frames.

## Failure clue

Template fetches remote assets, or captions overflow on long lines.

## Provenance

zhouxiaoka/autoclip skills/template-cloner/SKILL.md

## Links

- alternative to [Reverse-prompt a reference video into a recreation prompt](reverse-prompt-a-reference-video-into-a-recreation-prompt.md) (`method:reverse-prompt-a-reference-video-into-a-recreation-prompt`): produces a deterministic code template instead of a generation prompt
- part of [AutoClip](../repo/zhouxiaoka--autoclip.md) (`repo:zhouxiaoka/autoclip`): method:clone-a-reference-clip-style-into-a-validated-render-template provenance names 'zhouxiaoka autoclip'
