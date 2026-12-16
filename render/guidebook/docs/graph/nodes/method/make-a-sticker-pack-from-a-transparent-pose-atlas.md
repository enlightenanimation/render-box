# Make a sticker pack from a transparent pose atlas

Method · `method:make-a-sticker-pack-from-a-transparent-pose-atlas`

Make chat stickers by generating a 4x4 transparent atlas of distinct poses for one character, checking each cell, then adding captions and either light motion (nod, bounce) or full-body action frames, exported per pack style.

- Source: https://github.com/WoYun520/gif-factory/blob/e89003a4a6ca4fd0e9e39c8859851b58c82bc368/SKILL.md
- First published 2026-11-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/WoYun520/gif-factory)
- Also called: emoji pack, pose atlas, sticker gif
- 'emoji pack' also names, in rank order: `skill:render-box-sticker-and-emoji-pack`

## When to use

A character image or description should become a set of animated chat stickers.

## Decide

Pixel art at 320 px with hard pixel edges; illustration or photo at 512 px; each sticker needs its own pose, not the same face with new captions.

## Inputs

character reference, list of phrases, image generation tool

## Method

Plan one phrase, one visible pose or prop and one motion focus per sticker. Generate a 4x4 transparent atlas with spacing, fixed order and consistent framing; add text later. Open the atlas and check every cell for wrong, missing or cropped poses. Choose light motion or full action (joint face, head, shoulders, limbs); export with the matching script. Count only valid stickers.

## Expected artifact

a pack of GIF stickers with captions

## Check

every sticker has a distinct pose; pixel stickers keep hard edges after scaling

## Failure clue

whole-image warping instead of action; cropped hands or hair in atlas cells

## Provenance

WoYun520/gif-factory@e89003a4a6 SKILL.md; WoYun520/gif-factory@e89003a4a6 (root)/; WoYun520/gif-factory@e89003a4a6 examples/pixel-actions/; WoYun520/gif-factory@e89003a4a6 examples/mixed-actions/; WoYun520/gif-factory@e89003a4a6 examples/public-figures-hd/; WoYun520/gif-factory@e89003a4a6 examples/anime-stability/

## Links

- part of [gif-factory](../repo/woyun520--gif-factory.md) (`repo:woyun520/gif-factory`): method:make-a-sticker-pack-from-a-transparent-pose-atlas provenance names 'woyun520 gif factory'
- uses [GIF](../format/gif.md) (`format:gif`): method:make-a-sticker-pack-from-a-transparent-pose-atlas expected_artifact names 'gif'
