# sound.cues

Render Box operation · `op:sound.cues`

Resolves a cue sheet on the shared timeline: each cue is a small text file, sound/cues/<id>.cue.json, {"schema": "studio.cue.v2", "id", "kind": "music" | "ambience" | "hit", "at": {"t_s"} or {"bar", "beat"} or {"event", "offset_s"},...

- Source: ops.py (OPS['sound.cues'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: cue sheet, sound.cues, time sound cues, 音效提示表
- 'cue sheet' also names, in rank order: `method:drive-picture-and-procedural-sound-from-one-timeline-file`

## Guidance

Resolves a cue sheet on the shared timeline: each cue is a small text file, sound/cues/<id>.cue.json, {"schema": "studio.cue.v2", "id", "kind": "music" | "ambience" | "hit", "at": {"t_s"} or {"bar", "beat"} or {"event", "offset_s"}, "length_s", "intent" (what the sound is for, in words), "level_db" (-96 to 12), "track", "exclusive" (default true for music), "source" (a region id or an audio path), "onset" (whether sound.measure should find an onset at its start; default true for hits)}. cues lists the cue inputs (default: every input ending .cue.json); tempo is music/tempo.json ({"schema": "studio.tempo_map.v1", "bpm": [[beat, bpm]], "meter": [[beat, "4/4"]], "key": [[beat, "C major"]]}, beats as quarter-note beats written "7/2"), which places bar and beat anchors (bars and beats count from 1; default 120 bpm in 4/4); events is an events.jsonl ({id or kind and subject, t_s} a line) that event anchors name. Writes out/cues.json: every cue's start and end in seconds, and problems: an anchor that resolves to nothing, two cues with one id, a cue outside duration_s, and two cues on one track that overlap when either is exclusive (a conflict to settle by a 200 to 500 ms crossfade or a hard cut, never silently). pass is true when there are none. One cue a file is the merge unit, so two sessions add cues without touching each other's. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row sound.cues: writes out/cues.json

## Linked from

- [render-box-cinematic-short](../skill/render-box-cinematic-short.md) (`skill:render-box-cinematic-short`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MusicXML 4.0 timing and meter conventions](https://www.w3.org/2021/06/musicxml40/tutorial/midi-compatible-part/) · Reviewed 2026-12-12 · sound.cues converts bar and beat positions through meter changes into quarter-note beats, then accumulates seconds across tempo changes. The MusicXML tutorial gives an independent reference for the units.
  **Limit** · Render Box uses its own cue and tempo records. MusicXML import is not implied. Event offsets, duplicate IDs and exclusive-track collisions follow local rules.
