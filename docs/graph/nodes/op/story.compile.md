# story.compile

Render Box operation · `op:story.compile`

Compiles one story source into the forms the other ops take, and checks it on every path.

- Source: ops.py (OPS['story.compile'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: Ink script, branching story, story.compile, 分支剧情

## Guidance

Compiles one story source into the forms the other ops take, and checks it on every path. story is a .json input, studio.story.v1: title, fps, cast {id: {name, voice (an audio.direct voice) or design, height_m}}, places {id: {marks {character: [x, y]}}}, props [ids], facts [ids], start {scene, at {character: place}, holds {character: [props]}, knows {character: [facts]}}, and scenes [{id, place, enter [characters], beats, then choices [{text, to, needs, effects, canonical}] or next or end (an ending's id)}]. A beat {id, ...} is a line {speaker, to, text, direction, curve} or an action with who, plus needs ({character: {at, holds, knows}}), uses (props in hand), effects (move, take, give, drop, learn), tells (facts passed to everyone present) and shot {size, focal_mm}. Ids are letters, digits and _ (at most 40). Writes out/story.ink (ink, MIT, for branching dialogue: one knot a scene, tags #line #scene #speaker #shot #choice #ending, variables for where everyone is, who holds what and who knows what), out/previs/scene_NN.json and panels_NN.json for previs.render and board.from_previs (the first path to an ending, at most 16 shots a file, the camera kept on one side of the line), out/direction/NN.json for audio.direct (at most 12 lines a file), out/paths.json (studio.story_paths.v1: every path to an ending, each break with the path that reaches it), out/report.json and out/metrics.json. Blockers: continuity (on every path, nobody speaks to someone absent, uses a prop they do not hold, says what they do not know, or acts away from their place; each break names its code, beat and path), dead_ends (no scene without a way on that is not an ending), endings (at least one reachable) and ink_compiles (inkjs compiles the ink). Warnings: beat_coverage (every beat reached), endings_reached (every declared ending) and walk_complete (the walk was not cut at 5000 states). Play the ink with interactive.play. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row story.compile: writes out/paths.json
- uses [inkjs](../tool/inkjs.md) (`tool:inkjs`): ops.py row story.compile: its guidance names inkjs

## Linked from

- [render-box-web-play](../skill/render-box-web-play.md) (`skill:render-box-web-play`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [W3C State Chart XML specification](https://www.w3.org/TR/scxml/) · Reviewed 2026-12-12 · For story.compile, use an independent state diagram with guarded transitions to represent acquisition of the key and permission to open the door.
  **Limit** · The state chart is a reference model. Check valid and invalid paths independently and avoid assuming the compiler implements SCXML.
- [Ink conditional choices and variables](https://github.com/inkle/ink/blob/master/Documentation/WritingWithInk.md) · Reviewed 2026-12-12 · story.compile writes branching Ink with conditions on location, held props and knowledge. It carries these facts as variables and tags choices and beats for later playback.
  **Limit** · Only the canonical path drives film outputs. Softlock conclusions require a complete walk of the reachable state graph.
