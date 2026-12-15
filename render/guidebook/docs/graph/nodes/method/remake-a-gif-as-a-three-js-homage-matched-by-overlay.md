# Remake a GIF as a three.js homage matched by overlay

Method · `method:remake-a-gif-as-a-three-js-homage-matched-by-overlay`

Rebuild a short clip as a real-time three.js scene with your own characters: describe it, beat-sheet it, measure feature positions on a source frame, build with a shape kit, and iterate close-up rounds with an overlay comparison against the clip.

- Source: https://github.com/boxwrench/qwen4-35b-a3b-wrench/blob/62dcedf0194cb81279831c5d74bb7e1b974c61f4/skills/meme-gif-maker/SKILL.md
- First published 2026-12-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/boxwrench/qwen4-35b-a3b-wrench)
- Also called: caption meme page, gif homage, meme remake 3d

## When to use

Someone wants a 3D, animated or captioned version of a GIF or clip.

## Decide

Match framing, composition, poses at the same moments, palette, light and timing; never show the source frames in the result.

## Inputs

the clip, a page template, a geometry kit (blob, capsule, rounded box, lathe, tube, face rig, eased tracks)

## Method

Extract frames and a contact sheet. Write a plain description of the subject as the design spec, then a beat sheet with loop length, framing and timestamped poses. Measure where head, eyes, nose, mouth sit as fractions of the frame and place yours there. For face jokes build a face rig keyed to measured lids, brows and mouth. Expose a seekable loop contract. Do about ten close-up rounds and up to three framing passes using the compare image whose overlay row shows misplaced features as double images; then export captioned MP4 or GIF.

## Expected artifact

an index.html with editable captions and optional MP4/GIF exports

## Check

loop duration within 5 percent of the clip; overlay shows no double features; seek renders the exact moment

## Failure clue

stuck-on spheres reading as lumps; stopping after a first draft; framing looser than the clip

## Provenance

boxwrench/qwen4-35b-a3b-wrench@62dcedf019 skills/meme-gif-maker/SKILL.md; boxwrench/qwen4-35b-a3b-wrench@62dcedf019 skills/meme-gif-maker/examples/bounce/; boxwrench/qwen4-35b-a3b-wrench@62dcedf019 skills/meme-gif-maker/examples/kit-demo/

## Links

- part of [qwen4-35b-a3b-wrench](../repo/boxwrench--qwen4-35b-a3b-wrench.md) (`repo:boxwrench/qwen4-35b-a3b-wrench`): method:remake-a-gif-as-a-three-js-homage-matched-by-overlay provenance names 'boxwrench qwen4 35b a3b wrench'
- requires [three](../tool/three.md) (`tool:three`): method:remake-a-gif-as-a-three-js-homage-matched-by-overlay method names 'three'
- uses [GIF](../format/gif.md) (`format:gif`): method:remake-a-gif-as-a-three-js-homage-matched-by-overlay trigger names 'gif'
- uses [MP4](../format/mp4.md) (`format:mp4`): method:remake-a-gif-as-a-three-js-homage-matched-by-overlay method names 'mp4'
