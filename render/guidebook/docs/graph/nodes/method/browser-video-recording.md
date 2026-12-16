# Polished browser screen-recording videos from screenshots

Method · `method:browser-video-recording`

Separate browser control (real screenshots and states), a local renderer that composes them into a 60 fps 4K video with a natural cursor, click scale and zoom-follow framing, and verification with ffprobe and thumbnails.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/browser-video-recording/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: cursor animation, demo video, screen recording, zoom follow
- 'screen recording' also names, in rank order: `op:web.capture`, `skill:render-box-app-and-website-demo`

## When to use

Recording or re-recording browser actions for product demos or UI inspiration.

## Decide

Render from real captured states rather than relying on native screen recording; always provide an explicit cursor asset and hotspot.

## Inputs

Browser screenshots per step, click choreography, cursor PNG.

## Method

Drive the browser to capture each state; script click positions and zoom targets; render frames with cursor, click scale and eased zoom-follow at 60 fps 4:3 4K; encode MP4; probe and extract thumbnails.

## Expected artifact

An MP4 product walkthrough.

## Check

ffprobe confirms resolution, fps and duration; thumbnails show cursor on the clicked element.

## Failure clue

Solid-colour cursor overlay from a missing asset, jerky zoom, crop including browser chrome.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/browser-video-recording/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:browser-video-recording provenance names 'mengto skills'
