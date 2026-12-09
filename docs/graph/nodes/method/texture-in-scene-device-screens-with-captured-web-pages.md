# Texture in-scene device screens with captured web pages

Method · `method:texture-in-scene-device-screens-with-captured-web-pages`

When a 3D shot shows laptops or phones, build real web pages for each screen and map their captures onto the screen meshes.

- Source: known only from saved posts, which the public graph never names; no public page was found
- Also called: UI on 3D screens, screen replacement

## When to use

A Blender or Three.js shot contains visible device screens (laptops, phones, monitors).

## Decide

Render each screen's content as a real HTML page captured to an image or frame sequence, not a painted texture.

## Inputs

Screen mesh with UVs sized to the device aspect; one HTML page per screen; shot timing.

## Method

Write the page, capture it at the screen's pixel size (still or per-frame for animated typing), assign as an emissive texture on the screen UVs, keep aspect exact.

## Expected artifact

Rendered frames where each screen shows legible, consistent UI matching the story beat.

## Check

Crop a screen region from a final frame and read its text back (OCR) against the page source; check aspect has no stretch.

## Failure clue

Stretched or mirrored UI, unreadable text from wrong capture size, screens that stay static while typing is animated.

## Provenance

post:2125093111869120831 (Fable 5.2 Blender film workflow)

## Links

- uses [blender](../tool/blender.md) (`tool:blender`): method:texture-in-scene-device-screens-with-captured-web-pages trigger names 'blender'
