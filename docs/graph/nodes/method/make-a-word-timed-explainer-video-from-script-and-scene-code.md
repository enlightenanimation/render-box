# Make a word-timed explainer video from a script and scene code

Method · `method:make-a-word-timed-explainer-video-from-script-and-scene-code`

Write narration in script.md and drawings in scenes.js; a local voice (or paid voice or own recording) reads the script, Whisper times every word, each drawing appears on a named word, headless Chrome draws frames and ffmpeg muxes with music.

- Source: https://github.com/vincentsch/explainroo/blob/main/skills/explainroo/SKILL.md
- Also called: explainroo, voiceover explainer, word timed animation

## When to use

Someone asks for an explainer, tutorial, launch video or short with voice-over.

## Decide

Check language and voice limits first; keep paid services opt-in on the user's account.

## Inputs

Topic, length, style, language; optional recordings.

## Method

Write script.md; write scenes.js with elements cued to words; set video.json (language, voice, format); render; watch frames at cue points; adjust cues and timing; export MP4.

## Expected artifact

MP4 with narration, word-cued animation and optional music.

## Check

Each cue fires on its word in the aligned transcript; frames at cue times show the intended element.

## Failure clue

Cues drifting when narration changes; unsupported language and voice pairs.

## Provenance

vincentsch/explainroo skills/explainroo/SKILL.md, AGENTS.md, docs/*.md

## Links

- alternative to [Make a one-minute HTML explainer video clocked by the voice](html-explainer-video.md) (`method:html-explainer-video`): local Kokoro voice with Whisper word timing cues drawings to spoken words
- part of [explainroo](../repo/vincentsch--explainroo.md) (`repo:vincentsch/explainroo`)
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`)
- uses [MP4](../format/mp4.md) (`format:mp4`)
