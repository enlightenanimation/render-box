# Compose music as an editable session file with stem delivery

Method · `method:compose-music-as-an-editable-session-file-with-stem-delivery`

Write a composition as a JSON session (notes, tracks, tempo changes, sections, mix) that renders to WAV, stems, MIDI and a project, instead of choosing a preset loop.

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

- alternative to [music.midi](../op/music.midi.md) (`op:music.midi`): session file with sections and mix in one source
- implements [MIDI](../format/midi.md) (`format:midi`)
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`)
