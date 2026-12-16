# Keep a 2D animation as a per-frame CSV dope sheet

Method · `method:keep-a-2d-animation-as-a-per-frame-csv-dope-sheet`

Store a cut-out animation as one CSV row per frame (head angle, eyes, mouth, gesture, background, zoom) so edits are cell changes and rebuilds need no model call.

- Source: https://github.com/Automate-Animation/synctoon/blob/c7bb8942a2ecfc81b4d39fa495e611d9a7cb0efb/README.md
- First published 2024-08-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/Automate-Animation/synctoon)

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

repo:automate-animation/synctoon; saved reference

## Links

- uses [synctoon](../repo/automate-animation--synctoon.md) (`repo:automate-animation/synctoon`): method:keep-a-2d-animation-as-a-per-frame-csv-dope-sheet provenance names 'automate animation synctoon'
