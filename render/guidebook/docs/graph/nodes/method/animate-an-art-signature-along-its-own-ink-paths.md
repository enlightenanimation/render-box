# Animate an art signature along its own ink paths

Method · `method:animate-an-art-signature-along-its-own-ink-paths`

Write a signature on screen by revealing its actual ink layers stroke by stroke with a fixed rhythm (clean pause, quick body, slow tail), never by fading in a faint full copy or a left-to-right wipe.

- Source: https://github.com/WoYun520/gif-factory/blob/e89003a4a6ca4fd0e9e39c8859851b58c82bc368/skills/dynamic-art-signature/SKILL.md
- First published 2026-11-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/WoYun520/gif-factory)
- Also called: animated signature, handwriting reveal, ink stroke animation

## When to use

A name or signature lettering image must become a looping writing animation.

## Decide

Separate lettering, animation and delivery; keep the approved lettering when only speed or colour changes.

## Inputs

a flat lettering image (generated or supplied), layer masks for body and tail, timing defaults

## Method

Split the lettering into mutually exclusive layers (upper motif, body, tail). Plan only first and inspect six intermediate frames. Default loop about 4 s: blank 0.3 s, body written in about 1.2 s, tail slowed over about 0.7 s; with an upper motif add its quick stroke and a one-second pause. Order pen paths at loops so only the current pen tip advances. Export MP4 and GIF and audit the video.

## Expected artifact

MP4 at 60 fps and looping GIF, optional nine-cell grid of nine different runs

## Check

intermediate frames show no future strokes and no seams between body and tail; video audit passes

## Failure clue

a faint full signature under the reveal; strokes appearing out of order at loops; a wipe pretending to write backwards

## Provenance

WoYun520/gif-factory@e89003a4a6 skills/dynamic-art-signature/SKILL.md; WoYun520/gif-factory@e89003a4a6 skills/dynamic-art-signature/assets/adaptive/multifont/01/prompt.txt; WoYun520/gif-factory@e89003a4a6 skills/dynamic-art-signature/assets/examples/; WoYun520/gif-factory@e89003a4a6 examples/dynamic-signatures/

## Links

- part of [gif-factory](../repo/woyun520--gif-factory.md) (`repo:woyun520/gif-factory`): method:animate-an-art-signature-along-its-own-ink-paths provenance names 'woyun520 gif factory'
- uses [GIF](../format/gif.md) (`format:gif`): method:animate-an-art-signature-along-its-own-ink-paths method names 'gif'
- uses [MP4](../format/mp4.md) (`format:mp4`): method:animate-an-art-signature-along-its-own-ink-paths method names 'mp4'
