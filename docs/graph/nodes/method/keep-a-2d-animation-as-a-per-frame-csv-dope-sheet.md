# Keep a 2D animation as a per-frame CSV dope sheet

Method · `method:keep-a-2d-animation-as-a-per-frame-csv-dope-sheet`

Store a cut-out animation as one CSV row per frame (head angle, eyes, mouth, gesture, background, zoom) so edits are cell changes and rebuilds need no model call.

## When to use

Lip-synced 2D cut-out videos that need small manual fixes after generation.

## Decide

The CSV is the source; the video is always rebuilt from it.

## Inputs

Script or audio, word timings, puppet parts.

## Method

Model chooses per-word poses once; expand to per-frame rows; render frames from rows; to edit, change cells or insert rows to hold a pose; rebuild.

## Expected artifact

animation.csv and the rendered video.

## Check

Row count equals frame count; mouth shapes align with word timings.

## Failure clue

Row and audio frame counts drift after inserting held rows.

## Provenance

repo:automate-animation/synctoon; post:2127621209278091306

## Links

- uses [puppet.render](../op/puppet.render.md) (`op:puppet.render`)
- uses [synctoon](../repo/automate-animation--synctoon.md) (`repo:automate-animation/synctoon`)
