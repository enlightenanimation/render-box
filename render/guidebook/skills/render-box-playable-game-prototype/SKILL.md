---
name: render-box-playable-game-prototype
description: Make a small game someone can play and finish - a platformer room, a top-down dodger, a puzzle with levels, a card or turn-based duel, an idle clicker - as a self-contained web or Godot build with rules, a win state and a fail state, proved by a scripted play-through that wins, one that loses and repeated runs from one seed, plus a short capture. Use it for "a playable prototype of this idea", "a one-level platformer", "a tiny roguelike room", "test whether this mechanic is fun", "a game jam build". Not for a toy with no goal (render-box-interactive-piece), a trailer (render-box-game-trailer-and-store-capsule) or art assets alone (render-box-2d-sprite-tileset-and-ui-kit).
---

# Playable game prototype

Use it when the result is judged by play: there are rules, a way to win and a way to lose. A toy or shader with no goal goes to `render-box-interactive-piece`; a trailer for a game to `render-box-game-trailer-and-store-capsule`; sprites and tiles alone to `render-box-2d-sprite-tileset-and-ui-kit`.

## What done looks like

- A self-contained build (a web folder with `index.html`, or a Godot 4 project), zipped, running offline.
- A written rule sheet: the core loop in one sentence, controls, win state, fail state.
- Three scripted plays pass `interactive.play`: one reaches the win state, one reaches the fail state, and two runs from one seed agree tick by tick; no softlock and no runtime error.
- A 20 to 40 second capture of the winning play, and a poster.
- A note on what the prototype answered: the one question it was built to test.

## Define the look first

1. **`brief.md`:** the question the prototype answers, the core loop in one sentence (the verb, the challenge, the reward), session length.
2. **`rules.json`:** controls, win state, fail state, the 3 to 6 numbers that tune feel (speed, jump height, spawn rate, health).
3. **`look.json`:** the style, palette, internal resolution, and that placeholder art is acceptable until rung 4.
4. **`plays/`:** input scripts (schema `studio.input_script.v1`): one that wins, one that loses.
5. **From the person:** a reference game for feel, the platform, whether touch is needed.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Pixel art, a one-room dodger: goal: find out whether dodging with a dash is fun for 60 seconds · look: 320x180 scaled by whole numbers, 8 colours, the player readable against every tile, hits shown within 100 ms · fixed: the rules sheet, the controls, the seed · checks: the winning script reaches the goal; the losing script reaches the fail state; 2 runs from one seed agree; no softlock; then seen: a first-time player understands the goal without text · judge at: ticks 1, 600, 1800 and the last · trial limit: 3 branches a rung, 12 plays.
**Lookups.** `docs_list` then `docs_get` for: `render-box-playable-game-prototype`; the style file, here `docs/styles/pixel-art.md`; `render-box-web-play` (for `interactive.play`); `render-box-game-engines-physics` (for a Godot build); `render-studio-shots` (for `media.verify`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with playable game prototype"}`; `docs_list {q: "what number passes for playable game prototype"}`; `docs_list {q: "what should I do first on playable game prototype"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/index.html` · `src/game.js` · `src/rules.json` · `src/plays/win.json` · `src/plays/lose.json` · `assets/sprites.png`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `interactive.play` on the project in `src/` with the web engine, the script policy, `src/plays/win.json`, one seed and 2 runs as saved in the recipe; it writes the play record, the log, metrics and checkpoint images. One pull has not been timed here. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At ticks 1, 600, 1800 and the last of the winning script: the goal is reached, the two runs agree, no softlock, no runtime error; `media.verify` on the capture at its planned length; the losing script reaches the fail state in its own call. Then look. Compare with the parent at the same times. A fail names its cause and the direction of the next change. Run the game under several seeds and input scripts, then `measure.playtest` on their `out/play.json` files gives the clear rate, the difficulty band and where plays stop. For the plays, `interactive.bots` writes seeded input scripts in a genre's rhythm from your own script's goal and ticks.
**Ladder.** 1 grey rectangles with the state and step function and one verb, check: the same inputs give the same state · 2 win and fail states with both scripts, check: the winning script wins; the losing script loses · 3 tuning of the feel numbers, check: the winning script still wins; a random-policy run finds no softlock · 4 final shapes and palette (lookup), check: hit areas unchanged; player readable on every background · 5 feedback: hit pause, shake, sound cues (lookup), check: feedback within 100 ms; determinism still holds · 6 a second level or enemy and the capture (lookup), check: both levels winnable by script; the capture decodes at its planned length. Use the lowest rung that meets the request; go up one at a time. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: a game must run. Not for a generator: generated sprites or art may be assets (see the sprite kit).

## Steps

1. **Write the rule sheet** and the question the prototype answers. One verb, one challenge.
2. **State function first:** `state = step(state, dt, inputs)` and `draw(state)`, a fixed step of 1/60 s, a seeded generator, no wall clock.
3. **Expose the test surface** the player reads: step, send an action, get the state as plain numbers (position, health, score, won, lost).
3b. **KAPLAY** (`vendor/kaplay.js`, MIT) is the quick route for sprites, bodies and collisions in one page: drive
   it with the page drive (its loop runs on the player's clock), move it with `press` steps on `onKeyPress`
   handlers, and mirror won, lost and score onto `document.body.dataset` so `dom` can read them.
4. **Script two plays:** one that wins, one that loses. Run each with `interactive.play` (engine web, policy script). A determinism failure comes before everything else.
5. **Explore** with the random policy and 8 runs to find softlocks and states the scripts never reach.
6. **Tune** the feel numbers in `rules.json`, one at a time, re-running the winning script.
7. **Art and feedback** only after the rules pass: sprites from `render-box-2d-sprite-tileset-and-ui-kit`, effects from `render-box-game-vfx-and-particle-effect`.
8. **Capture** the winning play by replaying its script on the seek clock with `web.capture`; check it with `media.verify`; zip the build with the rule sheet.

A worked source-only world for the smallest version is in `examples/common/grid/playable-game-prototype/` (written from reading, not run).

## Add complexity in this order

1. One verb on a grey screen.
2. A challenge and a fail state.
3. A win state.
4. Tuned numbers.
5. Readable art.
6. Feedback and sound.
7. A second level, enemy or card.
8. Menu, restart and touch controls.

## Sub-kinds

- **Platformer room:** jump height and coyote time are the feel numbers; script a full clear.
- **Top-down dodger or shooter:** spawn rate rises with time; win by surviving.
- **Puzzle with levels:** every level has a scripted solution; the script is the proof it is solvable.
- **Turn-based or card duel:** state is discrete; test with a script a turn and assertions on the state.
- **Idle or clicker:** win at a stated total; test that numbers never overflow.
- **Narrative game:** an ink story compiled with `story.compile`, walked by `interactive.play` with the ink engine and the explore policy.
- **Godot build:** state from a node in group `render_state`; the same input scripts.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Stylized 3D (`stylized-3d`) | core | Small 3D arenas and runners with chunky readable shapes. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | core | Retro 3D rooms that are cheap to draw on a software renderer. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | core | Tile-based tactics and builders. | nothing |
| Flat vector (`flat-vector`) | core | Puzzle, card and casual games with clear shapes. | nothing |
| Pixel art (`pixel-art`) | core | The jam default: fixed internal size, whole-number scale, 8 to 16 colours. | nothing |
| Toon and cel (`toon-and-cel`) | works | Toon-shaded action rooms. | nothing |
| Anime (`anime`) | works | Visual-novel and duel games; ink stories fit. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Paper-layer platformers. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Notebook-doodle games; placeholder art that can stay. | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | works | Puppet characters in side-view games. | nothing |
| Kinetic typography (`kinetic-typography`) | works | Word and typing games. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | 1-bit and ASCII roguelikes. | nothing |
| Shader and generative (`shader-and-generative`) | works | Abstract score-attack games. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | Fake-terminal and hacking games. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | works | Two-tone stealth and text adventures. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Ship and corridor shooters. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | Arcade-style score chasers. | nothing |
| Photoreal 3D (`photoreal-3d`) | rare | Rare for this project type; no worked example was found. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Rare for this project type; no worked example was found. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | rare | Rare for this project type; no worked example was found. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Rare for this project type; no worked example was found. | nothing |
| Motion graphics (`motion-graphics`) | rare | Rare for this project type; no worked example was found. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | Rare for this project type; no worked example was found. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | rare | Rare for this project type; no worked example was found. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | rare | Rare for this project type; no worked example was found. | nothing |
| Analog film and archive (`analog-film-and-archive`) | rare | Rare for this project type; no worked example was found. | nothing |
| Footage with VFX (`footage-with-vfx`) | rare | Rare for this project type; no worked example was found. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Rare for this project type; no worked example was found. | nothing |

## Sound

Short event sounds per action and one loopable bed, started by the first input; level each to -18 to -16 so they sum safely.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Repeats from its seed | `interactive.play` with 2 runs | states agree tick by tick |
| Winnable | the winning script | goal reached |
| Losable | the losing script | fail state reached |
| Never stuck | random policy, 8 runs | no softlock |
| Capture | `media.verify` | decodes at its planned length |

## Not available yet

- A scripted play-through verifier per genre (a bot that can clear an unseen platformer or solve an unseen puzzle): the proof today is the hand-written winning script.
- A measure of fun: `measure.playtest` reports difficulty from many plays, a person judges the rest.
- A measured phone frame rate.
- Multiplayer and saved progress.

## A 2D game in one page (kaplay)

Write the game as one `index.html` with kaplay: copy `/opt/tools/vendor/kaplay.js` into the project's `vendor/` in a `sandbox.run` step and load it with a classic `<script src>` (a `file:` page cannot import modules). Keep every rule in kaplay handlers (`onKeyPress`, `onUpdate`, `onCollide`), seed with `randSeed`, and write the facts a test needs into `document.body.dataset` each update. Zip it and play it with `interactive.play`, engine web, drive page: `press` steps for keys and `dom` assertions on the data attributes for the goal. Measured 14 Dec 2026 on the CPU image: a kaplay 3001.0.19 page where seven ArrowRight presses move a box 40 px each reached the goal by tick 50 of 60, and interactive.play passed determinism, softlocks, runtime errors and every dom assertion (score 1.0). Source: https://github.com/kaplayjs/kaplay (MIT).
