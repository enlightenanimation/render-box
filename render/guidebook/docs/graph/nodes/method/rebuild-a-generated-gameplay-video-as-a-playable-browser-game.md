# Rebuild a generated gameplay video as a playable browser game

Method · `method:rebuild-a-generated-gameplay-video-as-a-playable-browser-game`

Treat a short generated gameplay clip as the design document: study its frames, write a spec, generate matching assets, build a Three.js game, then prove it with side-by-side frames and a scripted keyboard playtest recording.

- Source: https://github.com/lovisdotio/video-to-game/blob/d1a24fd8a47576ec4b3c36388b30deda0631def9/skills/video-to-game/SKILL.md
- Licence: MIT
- First published 2026-10-29 (day; repository created on GitHub) · [source](https://api.github.com/repos/lovisdotio/video-to-game)
- Also called: Three.js game from video, gameplay video prompt, playtest recording, video to game
- 'video to game' also names, in rank order: `repo:lovisdotio/video-to-game`

## When to use

A game concept or AI gameplay clip should become something playable.

## Decide

Generate the clip for rebuildability: one original one-verb mechanic, playable steady camera, no HUD or text, a short art direction, 10-15 s.

## Inputs

Gameplay video, asset generation access, Node with a headless browser recorder.

## Method

Sample a frame every quarter second, a contact sheet, palette and cuts; write the spec (camera, hero, core mechanic, layout, palette, light, key moment) before code. Generate assets from the video's own frames as references. Build from a game template with a state contract. Script a playtest that plays with the keyboard at real frame rate, record it, find the liveliest window, and compare game and video frames side by side.

## Expected artifact

A playable WebGL game, a playtest clip and a side-by-side poster.

## Check

Side-by-side frames match camera, palette and mechanic; scripted playtest exercises the mechanic without errors.

## Failure clue

Video shows fake HUD text or a mechanic that is never visible; spec skipped and the look drifts.

## Provenance

lovisdotio/video-to-game skills/video-to-game/SKILL.md and prompts/gameplay-video-prompts.md @d1a24fd

## Links

- part of [Video to Game](../repo/lovisdotio--video-to-game.md) (`repo:lovisdotio/video-to-game`): method:rebuild-a-generated-gameplay-video-as-a-playable-browser-game provenance names 'lovisdotio video to game'
- requires [MIT](../licence/mit.md) (`licence:mit`): licence field: MIT
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in lovisdotio/video-to-game at d1a24fd8a475: AGENTS.md names 'ffmpeg'
- uses [three](../tool/three.md) (`tool:three`): method:rebuild-a-generated-gameplay-video-as-a-playable-browser-game summary names 'three'
