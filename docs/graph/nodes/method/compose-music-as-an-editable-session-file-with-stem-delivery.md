# Compose music as an editable session file with stem delivery

Method · `method:compose-music-as-an-editable-session-file-with-stem-delivery`

Write a composition as a JSON session (notes, tracks, tempo changes, sections, mix) that renders to WAV, stems, MIDI and a project, instead of choosing a preset loop.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/music-studio/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: midi export, music composition json, score from brief, stems

## When to use

A person needs original music of a given length and use.

## Decide

Write a new structure for each brief; the example is not a genre template.

## Inputs

Brief, duration, optional MIDI or recording.

## Method

Read the session; write notes and arrangement per section; set mix; render; listen-check sections; deliver WAV, stems, MIDI and the session.

## Expected artifact

piece/session.json plus WAV, stems and MIDI.

## Check

Rendered length matches brief; every track has notes; stems sum to the mix.

## Failure clue

A reskinned example, silent tracks, clipping master.

## Provenance

github.com/autonomous-ai/openharness store/agents/music-studio

## Links

- implements [MIDI](../format/midi.md) (`format:midi`): method:compose-music-as-an-editable-session-file-with-stem-delivery summary names 'midi'
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:compose-music-as-an-editable-session-file-with-stem-delivery provenance names 'autonomous ai openharness'
