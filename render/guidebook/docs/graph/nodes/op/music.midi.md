# music.midi

Render Box operation · `op:music.midi`

Compiles MIDI regions to one Standard MIDI File and checks them, with no audio.

- Source: ops.py (OPS['music.midi'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: MIDI composition, MIDI sequencing, arrange chords, compose a melody, music.midi, note editing, piano roll, 作曲, 编曲

## Guidance

Compiles MIDI regions to one Standard MIDI File and checks them, with no audio. A region is music/regions/<id>.region.json: {"schema": "studio.midi_region.v1", "id", "track", "channel" (0 to 15), "start_beat", "length_beats", "instrument" (gm:<program>, sf:<.sf2 or .sf3 input>, sfz:<.sfz input> or lib:<an image instrument>), "program", "notes": {note_id: {"pitch", "start", "dur", "vel"}}, "cc": {lane_id: {"cc", "points": [[beat, value]], "step": "ramp" | "hold"}}, "bend": {lane_id: {"points"}}}. Beats are quarter-note beats as integers or rational strings ("1/3", "7/2"); a note's and a lane's beats count from the region's start. Notes and lanes are keyed by ids that never change: give each new note a new id and keep an edited note's id, so two sessions editing different notes merge without a conflict (a note edited on both sides, or new notes from both sides in one bar, goes to a merge session). regions lists the region inputs (default: every input ending .region.json); tempo is music/tempo.json as sound.cues reads it. Writes out/score.mid (format 1, 960 ticks a beat, a tempo track then a track per region in id order, CC ramps written every 64th note where the value changes) and out/regions.json: each region's time in seconds, notes and pitch range, its lanes' largest CC step, and problems (a note or lane outside its region, a CC step above 16, a zipper). The .mid is derived: rebuild it, never merge or edit it. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row music.midi: writes out/regions.json
- uses [MIDI](../format/midi.md) (`format:midi`): ops.py row music.midi: writes out/score.mid

## Linked from

- [ABC music notation](../format/abc.md) (`format:abc`) alternative to this
- [render-box-cinematic-short](../skill/render-box-cinematic-short.md) (`skill:render-box-cinematic-short`) uses this
- [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MIDI Association control change definitions](https://midi.org/midi-1-0-control-change-messages) · Reviewed 2026-12-12 · music.midi writes control changes alongside notes. Check expression on CC11 separately from sustain on CC64. For the damper switch, values below 64 mean off and values from 64 mean on.
  **Limit** · The compiler exempts held CC64–69 switches from its zipper warning while retaining the measured step. Check lane events in the file. Audible note release also depends on the receiving instrument.
- [mir_eval transcription matching](https://mir-eval.readthedocs.io/latest/api/transcription.html) · Reviewed 2026-12-12 · For music.midi, use one-to-one note matching with declared onset, offset and pitch tolerances and an explicit tempo map.
  **Limit** · The basic interval-and-pitch matcher has no track or velocity arguments. Enforce both conditions before matching and define how sustain affects note endings.
