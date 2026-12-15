# score.from_cuts

Render Box operation · `op:score.from_cuts`

Solves the music's tempo from the cut, so the score follows the edit: hits lists the cut's hard-hit frames (cuts and impacts the music must land on) at fps, and the cue inputs (studio.cue.v2, as for sound.cues; default every .cue.json)...

- Source: ops.py (OPS['score.from_cuts'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: music hit points, score to picture, score.from_cuts, spotting session, 配乐对齐剪辑

## Guidance

Solves the music's tempo from the cut, so the score follows the edit: hits lists the cut's hard-hit frames (cuts and impacts the music must land on) at fps, and the cue inputs (studio.cue.v2, as for sound.cues; default every .cue.json) are placed on the result. The tempo holds one base bpm (params.bpm; else the previous solution's; else the one from bpm_min to bpm_max, default 80 to 140, that needs the fewest corrections) and changes only in a segment whose hit would otherwise miss its beat by more than tolerance_frames (default 0.5): that segment alone takes the tempo that lands the hit exactly on a whole number of grid steps (grid 1, 1/2 or 1/4 of a beat), and the base resumes after it. Hit k (1 first, in time order) is the event hit:k a cue can anchor to ({"at": {"event": "hit:3"}}); tempo keeps its meter and key. After a re-cut, send the earlier out/score.json as previous: the base stays, segments the edit did not touch keep their tempo, and each cue is marked render (new, its text changed, or, for a music cue, the tempo under its span changed), shift (only its start moved: move the existing render) or keep. Writes out/tempo.json (studio.tempo_map.v1, for sound.cues, music.midi and music.render), out/score.json (studio.score_from_cuts.v1: each hit's beat and its error in frames, the segments, every cue's start, end and change, and both cut hashes) and out/metrics.json: blockers every hit within tolerance of its beat and every cue anchor resolved; a warning when a segment's tempo moves more than max_change_pct (default 8) from the base. Arithmetic only, on a CPU. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for music tempo solved from the cut. Not for rendering MIDI: use music.render.

## Choice

- Best for: music tempo solved from the cut
- Not for: rendering MIDI
- Instead: `music.render`
- Costs: cpu on cpu, start 45.0 s, 1 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 300 s
- Evidence (best_for, row): ops.py OPS['score.from_cuts'] guidance
- Evidence (costs, estimate): design estimate: arithmetic over at most 500 hits and a few hundred cue files, with a base-tempo search of 600 steps
- Evidence (limits, row): ops.py OPS['score.from_cuts'] params and guidance
- Evidence (instead, row): ops.py OPS['music.render'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row score.from_cuts: writes out/tempo.json

## Linked from

- [render-box-game-trailer-and-store-capsule](../skill/render-box-game-trailer-and-store-capsule.md) (`skill:render-box-game-trailer-and-store-capsule`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-short-film](../skill/render-box-short-film.md) (`skill:render-box-short-film`) uses this
- [render-box-showreel-breakdown-and-tool-demo](../skill/render-box-showreel-breakdown-and-tool-demo.md) (`skill:render-box-showreel-breakdown-and-tool-demo`) uses this
- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-mix](../skill/render-studio-mix.md) (`skill:render-studio-mix`) uses this
- [render-studio-score-sound](../skill/render-studio-score-sound.md) (`skill:render-studio-score-sound`) uses this
- [Flat vector](../style/flat-vector.md) (`style:flat-vector`) uses this
- [Mid-century modern cartoon](../style/mid-century-modern-cartoon.md) (`style:mid-century-modern-cartoon`) uses this
- [Jazz title sequence](../style/mid-century-modern-cartoon--jazz-title-sequence.md) (`style:mid-century-modern-cartoon/jazz-title-sequence`) uses this
- [Motion graphics](../style/motion-graphics.md) (`style:motion-graphics`) uses this
- [Photoreal 3D](../style/photoreal-3d.md) (`style:photoreal-3d`) uses this
- [Stylized 3D](../style/stylized-3d.md) (`style:stylized-3d`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [mir_eval beat timing for a separate comparison](https://mir-eval.readthedocs.io/latest/api/beat.html) · Reviewed 2026-12-12 · score.from_cuts fits a tempo map to hits given as frames. Check the worst grid error against tolerance_frames. For an independent timing check, convert frames to seconds with fps and retain hits from the opening frame.
  **Limit** · The beat metrics evaluate beat sequences. The local solver targets selected cut frames. The trim_beats helper can drop the first five seconds and the default F-measure window is 70 ms. Neither setting defines the local tolerance.
