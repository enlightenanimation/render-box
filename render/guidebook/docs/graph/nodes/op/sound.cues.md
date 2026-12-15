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

Resolves a cue sheet on the shared timeline: each cue is a small text file, sound/cues/<id>.cue.json, {"schema": "studio.cue.v2", "id", "kind": "music" | "ambience" | "hit", "at": {"t_s"} or {"bar", "beat"} or {"event", "offset_s"}, "length_s", "intent" (what the sound is for, in words), "level_db" (-96 to 12), "track", "exclusive" (default true for music), "source" (a region id or an audio path), "onset" (whether sound.measure should find an onset at its start; default true for hits)}. cues lists the cue inputs (default: every input ending .cue.json); tempo is music/tempo.json ({"schema": "studio.tempo_map.v1", "bpm": [[beat, bpm]], "meter": [[beat, "4/4"]], "key": [[beat, "C major"]]}, beats as quarter-note beats written "7/2"), which places bar and beat anchors (bars and beats count from 1; default 120 bpm in 4/4); events is an events.jsonl ({id or kind and subject, t_s} a line) that event anchors name. Writes out/cues.json: every cue's start and end in seconds, and problems: an anchor that resolves to nothing, two cues with one id, a cue outside duration_s, and two cues on one track that overlap when either is exclusive (a conflict to settle by a 200 to 500 ms crossfade or a hard cut, never silently). pass is true when there are none. One cue a file is the merge unit, so two sessions add cues without touching each other's. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for resolving a cue sheet's times. Not for mixing lanes: use mix.build.

## Choice

- Best for: resolving a cue sheet's times
- Not for: mixing lanes
- Instead: `mix.build`
- Costs: cpu on cpu, start 45.0 s, 0.5 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 300 s
- Evidence (best_for, row): ops.py OPS['sound.cues'] guidance
- Evidence (costs, estimate): design estimate: a few hundred JSON files read in Python
- Evidence (limits, row): ops.py OPS['sound.cues'] params and guidance
- Evidence (instead, row): ops.py OPS['mix.build'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row sound.cues: writes out/cues.json

## Linked from

- [render-box-cinematic-short](../skill/render-box-cinematic-short.md) (`skill:render-box-cinematic-short`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-short-film](../skill/render-box-short-film.md) (`skill:render-box-short-film`) uses this
- [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`) uses this
- [render-box-title-and-logo-sting](../skill/render-box-title-and-logo-sting.md) (`skill:render-box-title-and-logo-sting`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-mix](../skill/render-studio-mix.md) (`skill:render-studio-mix`) uses this
- [render-studio-score-sound](../skill/render-studio-score-sound.md) (`skill:render-studio-score-sound`) uses this
- [Hand-painted 3D](../style/hand-painted-3d.md) (`style:hand-painted-3d`) uses this
- [Infrared false-colour photo](../style/infrared-false-colour-photo.md) (`style:infrared-false-colour-photo`) uses this
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`) uses this
- [Photoreal 3D](../style/photoreal-3d.md) (`style:photoreal-3d`) uses this
- [Security camera footage](../style/security-camera-footage.md) (`style:security-camera-footage`) uses this
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MusicXML 4.0 timing and meter conventions](https://www.w3.org/2021/06/musicxml40/tutorial/midi-compatible-part/) · Reviewed 2026-12-12 · sound.cues converts bar and beat positions through meter changes into quarter-note beats, then accumulates seconds across tempo changes. The MusicXML tutorial gives an independent reference for the units.
  **Limit** · Render Box uses its own cue and tempo records. MusicXML import is not implied. Event offsets, duplicate IDs and exclusive-track collisions follow local rules.
