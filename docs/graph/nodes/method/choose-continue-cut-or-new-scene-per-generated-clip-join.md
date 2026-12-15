# Choose continue, cut or new scene per generated clip join

Method · `method:choose-continue-cut-or-new-scene-per-generated-clip-join`

For each generated clip pick its join: continue (carry the last latent frames and aligned audio, guide frame zero), cut (fresh start keeping cast and scene memory) or new scene, and set visual memory per box.

- Source: https://github.com/kadobot/comfyui-h3-continuity-studio/blob/30f7be23dd19ca38733fe9a3eeb5c3c05d2335af/skills/h3-continuity-joins/SKILL.md
- Licence: MIT
- First published 2026-11-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/KadoBOT/ComfyUI-H3-Continuity-Studio)
- Also called: clip joins, seam control, video continuation

## When to use

A long AI video is built from many short generated clips.

## Decide

Mix joins by what each shot needs; continuation only when motion truly carries over.

## Inputs

Timeline boxes, previous clip latents and audio, cast and scene memory.

## Method

1) Mark each box continue, cut, new scene or transition. 2) For continue, carry context frames and tick-aligned audio and add the previous last image as frame-0 guide. 3) Choose memory: cast, scene, scene tail, selected or off. 4) Render, read seam warnings, patch.

## Expected artifact

A timeline whose seams match their intent.

## Check

Inspect seams for freeze, flash or exposure jump; seam warnings clear.

## Failure clue

Opening-frame contrast flash on continuations; brightness drift across a chain.

## Provenance

kadobot/comfyui-h3-continuity-studio skills/h3-continuity-joins/SKILL.md

## Links

- part of [H3 Continuity Studio](../repo/kadobot--comfyui-h3-continuity-studio.md) (`repo:kadobot/comfyui-h3-continuity-studio`): method:choose-continue-cut-or-new-scene-per-generated-clip-join provenance names 'kadobot comfyui h3 continuity studio'
- requires [MIT](../licence/mit.md) (`licence:mit`): licence field: MIT
