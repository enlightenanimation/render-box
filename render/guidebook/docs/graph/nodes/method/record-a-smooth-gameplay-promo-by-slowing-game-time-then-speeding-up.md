# Record a smooth gameplay promo by slowing game time then speeding up

Method · `method:record-a-smooth-gameplay-promo-by-slowing-game-time-then-speeding-up`

When the browser recorder is fixed at 25 fps, run the game at half speed for twice the wall time, then speed the capture up 2x in FFmpeg for a 50 fps clip; patch out death so play never stops.

- Source: https://github.com/PlayableIntelligence/game-creator/blob/53676bd2a524989745ce7cbd4128c17e8a20dd3d/skills/promo-video/SKILL.md
- First published 2026-01-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/PlayableIntelligence/game-creator)
- Also called: gameplay recording, promo video, slow motion capture

## When to use

An autonomous promo or social clip of a browser game must look smoother than the capture tool's frame rate.

## Decide

Slow every game time system by the same factor rather than interpolating frames.

## Inputs

Running game on localhost; Chrome screencast recorder; FFmpeg; game source to find death paths.

## Method

1) Read the game source and monkey-patch every game-over path. 2) Scale all engine time systems by 0.5. 3) Set a 9:16 viewport and record for desired duration / 0.5. 4) Drive input with a scripted bot. 5) FFmpeg setpts to 2x speed and encode MP4.

## Expected artifact

A 50 fps portrait MP4 of continuous gameplay.

## Check

Probe the output frame rate and duration; scrub for a game-over screen.

## Failure clue

Some subsystem (tweens, physics, timers) left at full speed, so motion looks doubled after speed-up.

## Provenance

https://github.com/PlayableIntelligence/game-creator/blob/53676bd2a524989745ce7cbd4128c17e8a20dd3d/skills/promo-video/SKILL.md ; https://github.com/PlayableIntelligence/game-creator/blob/53676bd2a524989745ce7cbd4128c17e8a20dd3d/skills/record-promo/SKILL.md

## Links

- part of [game-creator](../repo/playableintelligence--game-creator.md) (`repo:playableintelligence/game-creator`): method:record-a-smooth-gameplay-promo-by-slowing-game-time-then-speeding-up provenance names 'playableintelligence game creator'
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): method:record-a-smooth-gameplay-promo-by-slowing-game-time-then-speeding-up inputs names 'ffmpeg'
- uses [phaser](../tool/phaser.md) (`tool:phaser`): read in playableintelligence/game-creator at 53676bd2a524: skills/promo-video/SKILL.md names 'phaser'
