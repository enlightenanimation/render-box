# Composite a moving vehicle interior from chroma-key window plates

Method · `method:composite-a-moving-vehicle-interior-from-chroma-key-window-plates`

Generate a vehicle interior with green windows, composite a background and lighting change into the windows, then generate video between the start and end stills and trim.

- Status: proposed
- Also called: car interior, green screen window, start end frame

## When to use

A shot inside a moving car, train or bus must stay consistent while the outside moves.

## Decide

Keep the interior and character fixed in stills; put motion only in the window plates and the start/end-frame video step.

## Inputs

Character reference; interior still with chroma-key windows; background plates.

## Method

Make the interior still with key-coloured windows; key and composite background plates plus expression and light variations into two stills; use them as first and last frames for a video model; cut the usable middle in the edit.

## Expected artifact

Short clip of the interior with moving scenery outside.

## Check

Interior pixels stay stable across the clip; window region shows continuous motion; no key colour remains.

## Failure clue

Green fringe at window edges or interior drift between first and last frame.

## Provenance

post:1989341634241147352 (manaimovie, Nano Banana plus Seedream/Vidu)

## Links

- uses [image.cutout](../op/image.cutout.md) (`op:image.cutout`)
- uses [render-studio-anchors](../skill/render-studio-anchors.md) (`skill:render-studio-anchors`)
