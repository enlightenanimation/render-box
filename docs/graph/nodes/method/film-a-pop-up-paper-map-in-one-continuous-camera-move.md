# Film a pop-up paper map in one continuous camera move

Method · `method:film-a-pop-up-paper-map-in-one-continuous-camera-move`

Make a papercraft pop-up map video in code: a tabletop paper map, one continuous camera route where each region's printed cards stand up as the camera arrives, day turning to night, tilt-shift depth of field, rendered frame by frame in headless Chrome and encoded with ffmpeg.

- Source: https://github.com/Moy339339/miami-popup-game-map/blob/48ff021a327e75b8b42ddf5fbc716fe2dad935c3/skills/popup-map/SKILL.md
- First published 2026-11-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/Moy339339/miami-popup-game-map)
- Also called: papercraft map, pop-up map video, tilt shift miniature
- 'tilt shift miniature' also names, in rank order: `style:isometric-and-miniature/tilt-shift-miniature`, `project:lemo-opuscar-style-library`

## When to use

A travel, city or game-map promo should look like a pop-up paper diorama filmed by a moving camera.

## Decide

Cards are generated as character and building sheets with exact counts; the map and timing are code.

## Inputs

a map, region list, card art sheets (exact count per sheet), duration about 45 s

## Method

Write the brief and art rules. Generate card sheets with exact counts and a lighting reference used only for light. Lay out the map and regions, route one continuous camera through them, pop each region's cards on arrival, animate day to night, add tilt-shift blur. Seek and capture each frame in headless Chrome and encode.

## Expected artifact

a continuous MP4 and the scene source

## Check

every region's cards are upright when the camera frames it; no frame drops in capture

## Failure clue

card sheets with the wrong number of figures; cuts instead of one move

## Provenance

Moy339339/miami-popup-game-map@48ff021a32 skills/popup-map/SKILL.md; Moy339339/miami-popup-game-map@48ff021a32 making-of/codex-atlas/round1_prompt.txt; Moy339339/miami-popup-game-map@48ff021a32 making-of/codex-atlas/round2_prompt.txt; Moy339339/miami-popup-game-map@48ff021a32 example/popup/; Moy339339/miami-popup-game-map@48ff021a32 example/web/

## Links

- part of [miami-popup-game-map](../repo/moy339339--miami-popup-game-map.md) (`repo:moy339339/miami-popup-game-map`): method:film-a-pop-up-paper-map-in-one-continuous-camera-move provenance names 'moy339339 miami popup game map'
- uses [MP4](../format/mp4.md) (`format:mp4`): method:film-a-pop-up-paper-map-in-one-continuous-camera-move expected_artifact names 'mp4'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): method:film-a-pop-up-paper-map-in-one-continuous-camera-move summary names 'ffmpeg'
- uses [three](../tool/three.md) (`tool:three`): read in moy339339/miami-popup-game-map at 48ff021a327e: README.md names 'three'
