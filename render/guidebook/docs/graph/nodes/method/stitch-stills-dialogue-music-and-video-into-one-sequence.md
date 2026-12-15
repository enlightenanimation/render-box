# Stitch stills, dialogue, music and video into one sequence

Method · `method:stitch-stills-dialogue-music-and-video-into-one-sequence`

Play an ordered clip list of stills, dialogue lines, music and video in the browser as one cut, with rules for how long a still holds, which sound belongs on a clip and how music ducks, then export MP4.

- Source: https://github.com/openstory-so/openstory/blob/27df9b25ff10ead41eb4c17d7fb844a011f80af0/packages/stitch/skills/stitch-player/SKILL.md
- First published 2025-08-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/openstory-so/openstory)
- Also called: animatic, clip list, previz cut, stitch player
- 'animatic' also names, in rank order: `style:hand-drawn-sketch-and-doodle/storyboard-and-animatic-sketch`

## When to use

A rough cut is needed before every shot is video.

## Decide

Hold a still for its dialogue length; keep music under dialogue.

## Inputs

Clip list with URLs, durations, frame aspect, music, subtitles.

## Method

Build the PlaybackClip list; set still holds from line durations; attach line audio to its clip; mix music bed; preview; export MP4.

## Expected artifact

A playable sequence and MP4.

## Check

Total duration equals sum of holds; dialogue intelligible over music.

## Failure clue

Stills cut before their line ends, unreadable remote URLs.

## Provenance

github.com/openstory-so/openstory packages/stitch

## Links

- alternative to [media.concat](../op/media.concat.md) (`op:media.concat`): browser preview of mixed stills and audio before rendering
- part of [OpenStory](../repo/openstory-so--openstory.md) (`repo:openstory-so/openstory`): method:stitch-stills-dialogue-music-and-video-into-one-sequence provenance names 'openstory so openstory'
