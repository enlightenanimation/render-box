# Declare the input frame window for a temporal effect

Method · `method:declare-the-input-frame-window-for-a-temporal-effect`

An effect that depends on neighboring media times must declare them even if a sequential preview already cached them.

- Source: docs/methods-audio-video.md#declare-the-input-frame-window-for-a-temporal-effect
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-audio-video.md#declare-the-input-frame-window-for-a-temporal-effect)

## Decide

Compute the required interval from the target frame and effect parameters. Keep the render independent of which target was requested previously.

## Expected artifact

Each result requests its own five exact input times. Matching readback across order and cache states demonstrates the correct dependency.

## Check

For a five-tap centered trail, render targets 50 and 5 in reverse order and repeat with cold caches.

## Provenance

[Pinned upstream reference](https://github.com/AcademySoftwareFoundation/openfx/blob/4249fe1b590a7e65caf4b1e4693b6b53220703f5/include/ofxImageEffect.h#L253) · [Upstream terms](https://github.com/AcademySoftwareFoundation/openfx/blob/4249fe1b590a7e65caf4b1e4693b6b53220703f5/LICENSE.md) (BSD-3-Clause).
