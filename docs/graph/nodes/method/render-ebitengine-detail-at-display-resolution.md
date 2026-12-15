# Render Ebitengine detail at display resolution

Method · `method:render-ebitengine-detail-at-display-resolution`

Trace the pixel path from asset to display and rasterise text and vector detail at the size it is shown: return outside size times device scale from layout, keep design coordinates as transforms, and isolate intentional pixel art in its own offscreen.

- Source: https://github.com/hajimehoshi/ebiten/blob/35c627a775c9e92c6ed78a579e494e83fb03a9e0/skills/avoiding-blurry-ebitengine-rendering/SKILL.md
- First published 2013-06-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/hajimehoshi/ebiten)
- Also called: blurry ebitengine, device scale factor, hidpi game rendering

## When to use

A 2D game or tool looks soft on high-DPI displays or after scaling.

## Decide

Render at display resolution by default; give a low-resolution offscreen only to layers that are meant to be pixel art.

## Inputs

The game's layout code, font faces, offscreens and scaling transforms.

## Method

Implement float layout returning outside dimensions times the monitor's device scale, read during layout so changes are seen. Draw scene and UI straight into that screen by transforming design units. Fit design space with s = min(W/w, H/h) and centred offsets, scale then translate. Set font size in destination pixels, reusing the face source. Render pixel-art layers into a reusable offscreen and composite with nearest filtering, then draw text on top at screen resolution.

## Expected artifact

Frames whose text and edges are sharp at the device resolution.

## Check

Capture a frame at device scale 2 and compare edge sharpness of glyphs against scale 1; no layer is enlarged from a smaller raster unless intended.

## Failure clue

UI cached into a small texture and enlarged, or device scale applied twice to fonts.

## Provenance

hajimehoshi/ebiten skills/avoiding-blurry-ebitengine-rendering/SKILL.md

## Links

- part of [Ebitengine](../repo/hajimehoshi--ebiten.md) (`repo:hajimehoshi/ebiten`): method:render-ebitengine-detail-at-display-resolution provenance names 'hajimehoshi ebiten'
- uses [Ebitengine](../tool/ebitengine.md) (`tool:ebitengine`): method:render-ebitengine-detail-at-display-resolution provenance names 'ebitengine'
