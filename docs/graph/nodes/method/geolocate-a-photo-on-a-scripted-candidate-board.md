# Geolocate a photo on a scripted candidate board

Method · `method:geolocate-a-photo-on-a-scripted-candidate-board`

Photo geolocation where scripts hold the candidate list and scoring, perception tools rank first, and the model only judges the top few; every claim must cite a command and file.

- Also called: candidate board, chronolocation, photo geolocation

## When to use

Locating or dating a photo where model prose tends to fabricate verification.

## Decide

Move every rule that can be code into the board; exclusion needs a computed clue, not an observation.

## Inputs

Photos, metadata, OCR, reverse search, map and terrain data.

## Method

Run intake (EXIF, OCR, reverse search); add clues and all candidates of a category to the board; rank satellite and street-view matches by machine first; compute bearings before naming structures; demand two independent constraints for sub-100 m precision; report coordinates, radius, evidence and tiered confidence.

## Expected artifact

Coordinates with error radius, evidence images, confidence tier.

## Check

Each conclusion points to a run command and its output file; a repeat with a different crop agrees.

## Failure clue

Picking the most famous place of a kind; claims of a map match with no file produced.

## Provenance

skills/geo-sleuth/SKILL.md, oldcircle/geo-sleuth@4f62919e

## Links

- part of [geo-sleuth](../repo/oldcircle--geo-sleuth.md) (`repo:oldcircle/geo-sleuth`)
