# Build a pop-up papercraft world in the browser

Method · `method:papercraft-pop-up-diorama-style`

Any subject as a pop-up book: flat cards with 1.5-3 percent thickness on hinges from a printed ground, dead-matte diffuse light from one low side key, soft coloured shadows, a tilt-shift macro lens and springy hinge motion, built with three.js or Canvas/SVG without image generation.

- Source: https://github.com/xikhar/papercraft/blob/30e9aaff8aa244e2237f3ea8921952dcd2e8cda8/skills/papercraft/SKILL.md
- First published 2026-11-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/xikhar/papercraft)
- Also called: cut paper style, paper diorama, papercraft, pop-up book
- 'paper diorama' also names, in rank order: `method:build-one-handcraft-miniature-scene-and-reuse-it-across-web-book-video-and-posters`, `method:render-a-code-drawn-paper-diorama-story-clip`
- 'papercraft' also names, in rank order: `repo:xikhar/papercraft`
- 'pop up book' also names, in rank order: `style:paper-collage-clay-and-stop-motion/pop-up-book`, `method:build-a-pop-up-papercraft-scrollytelling-diorama`, `repo:giabaojs/folio-popup-book`

## When to use

Something should look, move or sound like paper: a game, scene, page, animation or reel.

## Decide

Choose a structure type per piece (card, layered cards, cross, folded volume, stepped relief); never sculpted volume.

## Inputs

Subject and palette, format (16:9, 9:16, square), the kit's paper, hinge, light and lens code.

## Method

Decide the world; build pieces from structure types; print ink on cardstock textures; light with one key 45-65 degrees off axis; add coloured soft shadows; frame with a long lens and narrow focus band; animate hinges with overshoot; capture and check clipping and matte.

## Expected artifact

A browser scene or captured video in the papercraft look.

## Check

Clipped pixels under about 1 percent; no specular; cut-outs extracted without backdrop rims (cutout test).

## Failure clue

Zero-thickness stickers, foam-board thickness, glossy sheen, flat standees where a folded volume belongs.

## Provenance

https://github.com/xikhar/papercraft/blob/main/skills/papercraft/SKILL.md

## Links

- part of [papercraft](../repo/xikhar--papercraft.md) (`repo:xikhar/papercraft`): method:papercraft-pop-up-diorama-style expected_artifact names 'papercraft'
- uses [web.capture](../op/web.capture.md) (`op:web.capture`): read in xikhar/papercraft at 30e9aaff8aa2: skills/papercraft/assets/examples/built-ground.js names 'three', which op:web.capture runs (tool:three)
- uses [three](../tool/three.md) (`tool:three`): method:papercraft-pop-up-diorama-style summary names 'three'

## Linked from

- [Cut-out extraction checked on drawn sheets with a known answer](../verifier/cutout-rim-error-on-known-sheets.md) (`verifier:cutout-rim-error-on-known-sheets`) verifies this
