# Cut a mod showcase video from contact sheets

Method · `method:cut-a-mod-showcase-video-from-contact-sheets`

Record only the game window with its own audio, pick moments from contact sheets of the recording, and edit a short clip with one-line titles and credits ready to post.

- Source: https://github.com/rehan-remade/universal-modder/blob/a34eae75732d7fd5e7810abde188063e72829525/.agents/skills/showcase-video/SKILL.md
- First published 2026-09-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/rehan-remade/universal-modder)
- Also called: contact sheet, gameplay clip, mod trailer, showcase video
- 'contact sheet' also names, in rank order: `op:image.sheet`, `verifier:animation-contact-hook-phone-sheet-qa`, `method:read-a-screen-capture-through-its-contact-sheet-and-transcript`

## When to use

A finished mod needs a short video for social posts.

## Decide

Select by looking at contact sheets, not by scrubbing; keep game audio only.

## Inputs

Recordings of the game window.

## Method

Record, extract contact sheets at a fixed interval, mark the strongest moments, cut them in order with animated one-line titles and credits, export in the platform's format.

## Expected artifact

A short MP4 ready to post.

## Check

Each chosen moment is visible in the sheet; audio has no system sounds.

## Failure clue

Desktop audio captured; titles covering the action.

## Provenance

rehan-remade/universal-modder .agents/skills/showcase-video/SKILL.md

## Links

- part of [universal-modder](../repo/rehan-remade--universal-modder.md) (`repo:rehan-remade/universal-modder`): method:cut-a-mod-showcase-video-from-contact-sheets provenance names 'rehan remade universal modder'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in rehan-remade/universal-modder at a34eae75732d: .agents/skills/showcase-video/SKILL.md names 'ffmpeg'
