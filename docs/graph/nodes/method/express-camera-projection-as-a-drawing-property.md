# Express camera and projection in words the image model honours

Method · `method:express-camera-projection-as-a-drawing-property`

Bucket numeric angles into qualitative registers and face-visibility phrases; for drawn mediums describe projection as a property of the drawing (flat plan view) rather than camera hardware, which triggers photorealism.

- Source: https://github.com/eren23/openflipbook/blob/862a75b51ade76aa66c3c2e89700bd5534ff5173/docs/research/08-camera-prompting.md
- First published 2026-04-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/eren23/openflipbook)
- Also called: camera prompting, projection language, view grammar

## When to use

A prompt must set viewpoint, pitch or projection for an image model.

## Decide

Never let raw degrees carry the view alone; avoid lens and drone words on non-photographic styles.

## Inputs

Target pitch, azimuth, height, field of view, medium.

## Method

1. Map numbers to bins (eye level, low angle, top-down). 2. Add which faces are visible. 3. For drawn styles phrase as drawn in plan or elevation. 4. Suppress unwanted views with both a positive and a negative phrase.

## Expected artifact

An image whose viewpoint matches the requested bin.

## Check

Measure view class over seeds per phrasing; keep the phrasing with the best hit rate.

## Failure clue

Every view looks similar: numbers were the only carrier of the angle.

## Provenance

eren23/openflipbook docs/research/08-camera-prompting.md

## Links

- part of [openflipbook](../repo/eren23--openflipbook.md) (`repo:eren23/openflipbook`): method:express-camera-projection-as-a-drawing-property provenance names 'eren23 openflipbook'
