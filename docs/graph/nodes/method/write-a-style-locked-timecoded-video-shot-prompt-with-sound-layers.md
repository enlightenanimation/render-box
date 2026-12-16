# Write a style-locked, timecoded video shot prompt with sound layers

Method · `method:write-a-style-locked-timecoded-video-shot-prompt-with-sound-layers`

Write each 15 s video shot as a fixed style anchor paragraph, a global motion note, and 3 s timecoded beats naming shot size, camera move, referenced character images and dialogue, plus music, ambience and effects.

- Source: https://github.com/liangdabiao/han-gongbi-seedance-storyboard/blob/62d34b26ab482f930e457b0bccc05dac24f59f8f/SKILL.md
- First published 2026-12-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/liangdabiao/han-gongbi-seedance-storyboard)
- Also called: Seedance storyboard prompt, timecoded shot prompt

## When to use

A multi-shot AI short drama must keep one painted style and complete sound.

## Decide

Repeat the same style anchor verbatim in every shot; bind characters to numbered reference images.

## Inputs

Script, style guide, palette, character and scene reference images.

## Method

Write script; generate assets with style-only reference images; per shot write anchor, negatives, motion note, beats 0-3, 3-6 ... with @image references and spoken lines; add five sound layers; submit with images in declared order.

## Expected artifact

Shot prompts and request payloads per episode.

## Check

Generated clips keep palette and line style across shots; characters match references.

## Failure clue

Style drift between shots; reference image order mismatched to @ numbers.

## Provenance

liangdabiao/han-gongbi-seedance-storyboard SKILL.md; 刮骨疗毒项目/prompts/E01-E05.txt

## Links

- part of [han-gongbi-seedance-storyboard](../repo/liangdabiao--han-gongbi-seedance-storyboard.md) (`repo:liangdabiao/han-gongbi-seedance-storyboard`): method:write-a-style-locked-timecoded-video-shot-prompt-with-sound-layers provenance names 'liangdabiao han gongbi seedance storyboard'
