# board.from_previs

Render Box operation · `op:board.from_previs`

A storyboard from previs (worker/board.py's docstring): panels is a studio.panels.v1 file, panels in story order, each {id, camera_ref: {shot, frame}, duration_frames, action, dialogue: [{id, speaker, text, audio?, start?, end?}], cues:...

- Source: ops.py (OPS['board.from_previs'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: board.from_previs, previs boards, storyboard panels, 分镜生成

## Guidance

A storyboard from previs (worker/board.py's docstring): panels is a studio.panels.v1 file, panels in story order, each {id, camera_ref: {shot, frame}, duration_frames, action, dialogue: [{id, speaker, text, audio?, start?, end?}], cues: [{id, text?, src?, start?, end?}]}; its panel ids are the keys the typed merge (panels) works on. scene is the previs scene, previs its out/dump.json, frames the previs PNGs the panels show (<shot>_<frame>.png, matched by name; ask previs.render for a panel's frame with its frames param). Writes out/board.png (the sheet, four panels a row with captions), out/board.svg (the same page; svg.render makes a PDF), out/panels/<id>.png, out/script.json, out/animatic.timeline.json (studio.timeline.v1: the panels on a camera lane, each speaker's recorded lines on a voice lane timed by their WAVs, script lines and cues on cue lanes, paths under root, default board, where you save out/) and out/metrics.json: B00 every panel resolves to a previs frame and its picture, B01 every previs shot has a panel, B02 the 180-degree line, B03 screen direction and B04 eyelines across consecutive panels of one scene, B08 the animatic passes the checks world_perf_check runs, B09 every line and cue fits its panel, and warnings B05 headroom, B06 rule of thirds, B07 the subject readable on a 160 px thumbnail. Save out/ under root in the world and run world_perf_check on root/animatic.timeline.json to check it there. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for storyboard panels from previs shots. Not for rendering the previs itself: use previs.render.

## Choice

- Best for: storyboard panels from previs shots
- Not for: rendering the previs itself
- Instead: `previs.render`
- Costs: cpu on cpu, start 45.0 s, 3 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['board.from_previs'] guidance
- Evidence (costs, estimate): design estimate: Pillow pastes up to 48 frames and draws their captions; the checks are arithmetic over the previs dump
- Evidence (limits, row): ops.py OPS['board.from_previs'] params and guidance
- Evidence (instead, row): ops.py OPS['previs.render'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [render-box-cinematic-short](../skill/render-box-cinematic-short.md) (`skill:render-box-cinematic-short`) uses this
- [render-box-short-film](../skill/render-box-short-film.md) (`skill:render-box-short-film`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-pipeline-live-action-film](../skill/render-pipeline-live-action-film.md) (`skill:render-pipeline-live-action-film`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-previs](../skill/render-studio-previs.md) (`skill:render-studio-previs`) uses this
- [render-studio-shot-cards](../skill/render-studio-shot-cards.md) (`skill:render-studio-shot-cards`) uses this
- [render-studio-storyboard](../skill/render-studio-storyboard.md) (`skill:render-studio-storyboard`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [OpenTimelineIO time range reference](https://opentimelineio.readthedocs.io/en/latest/api/python/opentimelineio.opentime.html) · Reviewed 2026-12-12 · For board.from_previs, use a frame rate and exclusive end frames to calculate the expected start and duration of every panel in an independent edit list.
  **Limit** · Timeline arithmetic cannot establish that a panel shows the correct shot. Compare each frame reference, including deliberate repeats, and verify dialogue and cue offsets.
- [Pillow ImageDraw text placement](https://pillow.readthedocs.io/en/stable/reference/ImageDraw.html) · Reviewed 2026-12-12 · board.from_previs places labeled panels on a PNG sheet using Pillow. The worker pairs camera_ref shot and frame with a supplied previs picture and draws the panel text below its thumbnail.
  **Limit** · The drawing API covers the sheet. Shot coverage, dialogue timing and continuity depend on the supplied scene, dump and panel data.
