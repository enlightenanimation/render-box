# interactive.play

Render Box operation · `op:interactive.play`

Plays an interactive piece headless and reports what a player can reach.

- Source: ops.py (OPS['interactive.play'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: exercise an interactive scene, interactive playback, interactive.play, 交互场景回放

## Guidance

Plays an interactive piece headless and reports what a player can reach. project is one of the call's inputs: an ink story (.ink or compiled .json, from story.compile), a Godot 4 project (.zip holding project.godot, or an exported .pck), or a web build (.zip holding index.html); engine is read from the name unless given. ink: policy explore (default) walks every state breadth first from saved states up to max_states (default 2000), script follows input_script's choices (indexes or choice texts), random plays runs (default 8) seeded playthroughs. Blockers: dead_ends (a state with no choice that is not an ending), softlocks (states from which no ending can be reached, on a complete walk), endings (at least one) and, given story (the studio.story.v1 the ink was compiled from), continuity (the ledger replayed along every path by the ink's tags). A kaplay game (kaplay 3001.0.19, MIT; the image's /opt/tools/vendor/kaplay.js, copied into the zip as vendor/kaplay.js by a sandbox.run step, and loaded as a classic script, not a module, since a file: page cannot import modules) plays with drive page: its requestAnimationFrame loop runs on the player's clock, press steps reach its onKeyPress handlers, and the game writes its state into the DOM (body data attributes) for dom assertions. Measured 14 Dec 2026 on the CPU image: a kaplay 3001.0.19 page where seven ArrowRight presses move a box 40 px each reached the goal by tick 50 of 60, and interactive.play passed determinism, softlocks, runtime errors and every dom assertion (score 1.0). Best for a playable 2D prototype written in one page. Not for a 3D or physics-heavy game: use a Godot project. Godot and web: two runs from the same seed at fixed steps, by input_script (studio.input_script.v1: fps 60, ticks 600, stall_ticks 240, hold_ticks 12, inputs [{tick, action, down}], milestones [{name, key, equals or at_least}] with keys as dot paths into the game's state, goal (a milestone's name), assertions [{tick, key, equals}]) or seeded random actions every hold_ticks from the game's own input map. Blockers: determinism (both runs' state hashes agree tick by tick), softlocks (no state change for stall_ticks while input is given), runtime_errors, assertions and goal. A Godot game puts its state in get_state() on a node in group render_state (else every node's position is read); a web page exposes window.__game {step(dt), sendAction(name, down), getState(), actions}, and its clock and Math.random are driven by the player. A web page that is not a game (a site, a form, an app screen) is played with the script's drive page: steps [{tick, do: click, hover, type (selector, text), press (key), select (selector, value) or scroll (dx, dy)}] act on its DOM, its setTimeout, setInterval and requestAnimationFrame run on the player's clock, CSS transitions and animations are cut to their end state, and only file:, data: and blob: requests load. In either drive, viewport [w, h] (default 1280x720) sizes the page, dom [{tick, selector, and one of count, text, contains, visible, or attr with value}] reads the first match at its tick (blocker dom_assertions), and checkpoints [{tick, name, reference, max_mismatch}] (at most 32) save out/checkpoints/<name>.png, each diffed against its reference (a .png among the call's inputs): blocker reference_diff fails a size change or more than max_mismatch (default 0.01) of the pixels off by more than 16 of 255. A step that cannot run is a runtime error. Web builds run in the image's Chrome through puppeteer-core (the HyperFrames install), not Playwright, which the image lacks. A web build whose index.html names vendor/<library> (kaplay.js, p5.min.js, vizzu/, ...) without carrying it gets the image's copy beside it, as web.capture does. A KAPLAY game (vendor/kaplay.js, KAPLAY 3001.0.19, MIT) is played with the page drive: its loop runs on requestAnimationFrame, which that drive runs on the player's clock, and press steps reach its onKeyPress handlers; mirror its outcome into the DOM (for example body data-won) and check it with dom. Best for a quick arcade or platform prototype with sprites, bodies and collisions. Not for a game bound for consoles or app stores: use a Godot project. Writes out/play.json (studio.play.v1), out/play_log.jsonl (each state or tick) and out/metrics.json. Godot is in images built with the second tool wave. A web or Godot call is refused NOT_IN_IMAGE on an image whose bake did not pass that engine's case. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for playing an ink, Godot or web game headless. Not for scoring difficulty: use measure.playtest.

## Choice

- Best for: playing an ink, Godot or web game headless
- Not for: scoring difficulty
- Instead: `measure.playtest`
- Costs: cpu on cpu, start 45.0 s, 30 s per call (estimate)
- Limits: policy explore (default) walks every state breadth first from saved states up to max_states (default 2000), script follows input_script's ch; In either drive, viewport [w, h] (default 1280x720) sizes the page, dom [{tick, selector, and one of count, text, contains, visible, or attr; A web or Godot call is refused NOT_IN_IMAGE on an image whose bake did not pass that engine's case; wall 1800 s
- Evidence (best_for, row): ops.py OPS['interactive.play'] guidance
- Evidence (costs, estimate): design estimate: an ink walk in Node, or two headless runs of a small game at fixed steps; not yet measured
- Evidence (limits, row): ops.py OPS['interactive.play'] params and guidance
- Evidence (instead, row): ops.py OPS['measure.playtest'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row interactive.play: writes out/play.json
- uses [chrome-headless-shell](../tool/chrome-headless-shell.md) (`tool:chrome-headless-shell`): ops.py row interactive.play: its guidance names Chrome
- uses [godot](../tool/godot.md) (`tool:godot`): ops.py row interactive.play: its guidance names godot
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): ops.py row interactive.play: its guidance names HyperFrames
- uses [kaplay](../tool/kaplay.md) (`tool:kaplay`): ops.py row interactive.play: its guidance names kaplay
- uses [vizzu](../tool/vizzu.md) (`tool:vizzu`): ops.py row interactive.play: its guidance names vizzu

## Linked from

- [render-box-2d-sprite-tileset-and-ui-kit](../skill/render-box-2d-sprite-tileset-and-ui-kit.md) (`skill:render-box-2d-sprite-tileset-and-ui-kit`) uses this
- [render-box-glsl](../skill/render-box-glsl.md) (`skill:render-box-glsl`) uses this
- [render-box-interactive-piece](../skill/render-box-interactive-piece.md) (`skill:render-box-interactive-piece`) uses this
- [render-box-interactive-simulation-demo](../skill/render-box-interactive-simulation-demo.md) (`skill:render-box-interactive-simulation-demo`) uses this
- [render-box-lottie-thorvg](../skill/render-box-lottie-thorvg.md) (`skill:render-box-lottie-thorvg`) uses this
- [render-box-playable-game-prototype](../skill/render-box-playable-game-prototype.md) (`skill:render-box-playable-game-prototype`) uses this
- [render-box-ui-screen-and-design-system](../skill/render-box-ui-screen-and-design-system.md) (`skill:render-box-ui-screen-and-design-system`) uses this
- [render-box-web-play](../skill/render-box-web-play.md) (`skill:render-box-web-play`) uses this
- [render-pipeline-game-art](../skill/render-pipeline-game-art.md) (`skill:render-pipeline-game-art`) uses this
- [render-pipeline-game-cinematics](../skill/render-pipeline-game-cinematics.md) (`skill:render-pipeline-game-cinematics`) uses this
- [render-studio-brief](../skill/render-studio-brief.md) (`skill:render-studio-brief`) uses this
- [Brutalist web](../style/brutalist-web.md) (`style:brutalist-web`) uses this
- [Terminal index page](../style/brutalist-web--terminal-index.md) (`style:brutalist-web/terminal-index`) uses this
- [Flat vector](../style/flat-vector.md) (`style:flat-vector`) uses this
- [Waves, optics and fields](../system/waves-optics-and-fields.md) (`system:waves-optics-and-fields`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Ink runtime integration guide](https://github.com/inkle/ink/blob/master/Documentation/RunningYourInk.md) · Reviewed 2026-12-12 · For the Ink branch of interactive.play, continue until the story needs a choice or ends. Record the available choices and replay the same selections from a known saved state.
  **Limit** · Two visits to the same passage can have different variables and choices. Bound loops and disclose unexplored states before claiming coverage.
- [Godot headless, script and fixed-fps command options](https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html) · Reviewed 2026-12-12 · interactive.play with engine godot uses a headless script and a fixed frame clock. Scripted or seeded inputs drive ticks while the driver hashes reported game state or node positions.
  **Limit** · The worker must carry proof for this engine. Position-only fallback can miss inventory, score and other hidden changes. Fixed frame cadence alone cannot prove determinism.
