---
name: render-box-web-play
description: Compile branching Ink stories, check narrative continuity and explore reachable endings. Test a web page by playing it on Render Box with interactive.play's page drive - a JSON script of clicks, typing, key presses and scrolls on a seeded clock, DOM assertions at set ticks, and screenshots diffed against reference images. Load it when you have built or changed a site, a form, an app screen or a web game and want proof that it behaves, before you call a page done.
---

# Playing a page on Render Box

Read `render-box` first for the call flow and `render-box-pages` for how a page is laid out and kept off the network.
This skill is what the map calls web play. There is no operation of that name: it is `interactive.play` with `engine: "web"` and `"drive": "page"` in the input
script, not a second op. The same engine plays a game that exposes `window.__game`; that drive is described in the
op's guidance (`render_ops`).

## Branching dialogue and Ink

Call `story.compile` with `story` pointing to a `studio.story.v1` JSON file. Give each character an initial
place, possessions and knowledge in `start`. Describe the cast and places, then each scene's beats, needs,
effects and exits. Give each terminal scene an ending id. Read `out/paths.json` for the first failing beat
and the choices that reach it. Fix the missing move, handoff or information in the source on that path.
Check `out/metrics.json` for continuity, dead ends, reachable endings and Ink compilation. A truncated walk
leaves paths unverified even when the first path produced usable previs and direction files.

Pass `out/story.ink` as `project` to `interactive.play` with `engine` set to `ink`, `policy` to `explore` and
the source as `story` for continuity. Inspect `out/play.json` and `out/metrics.json` for softlocks and endings.
Use a scripted choice sequence to isolate a broken branch. The sections below cover the web page drive.

## What it does

The page (a `.zip` holding `index.html` at its top, with every file it loads) opens in the image's Chrome at the
script's `viewport`. Before the page's own code runs, `Math.random` is seeded, and `Date.now`, `performance.now`,
`setTimeout`, `setInterval` and `requestAnimationFrame` follow the player's clock. Each tick the player runs that
tick's steps, then moves the clock by `1/fps`: every timer that falls due fires in time order, then one animation
frame. CSS transitions and animations are cut to their end state. Only `file:`, `data:` and `blob:` requests load.
The whole run is played twice from the same seed; any difference is a `determinism` failure at its first tick.

## The script

```json
{"schema": "studio.input_script.v1", "fps": 10, "ticks": 40, "stall_ticks": 30, "drive": "page",
 "viewport": [390, 844],
 "steps": [{"tick": 2, "do": "type", "selector": "#name", "text": "Ada"},
           {"tick": 3, "do": "click", "selector": "button[type=submit]"},
           {"tick": 4, "do": "press", "key": "Escape"},
           {"tick": 5, "do": "select", "selector": "#size", "value": "m"},
           {"tick": 6, "do": "hover", "selector": "nav a.pricing"},
           {"tick": 7, "do": "scroll", "dx": 0, "dy": 900}],
 "dom": [{"tick": 1, "selector": ".error", "count": 0},
         {"tick": 10, "selector": "#status", "text": "Thanks, you are on the list"},
         {"tick": 10, "selector": "form", "visible": false},
         {"tick": 10, "selector": "#name", "attr": "aria-invalid", "value": "false"},
         {"tick": 10, "selector": "h1", "contains": "Thanks"}],
 "checkpoints": [{"tick": 10, "name": "signed_up", "reference": "signed_up.png", "max_mismatch": 0.01},
                 {"tick": 39, "name": "pricing"}]}
```

- A tick is `1/fps` seconds of the page's time. Put a step on the tick a person would act on, and an assertion on a
  tick after the page's own timers have had time to run (a 300 ms debounce at `fps` 10 is three ticks).
- `dom` reads the first element the selector matches. One test each: `count` (how many match), `text` (whitespace
  collapsed), `contains`, `visible` (has a box, not hidden, not transparent) or `attr` with its `value`.
- A checkpoint saves `out/checkpoints/<name>.png`. With a `reference` (a `.png` among the call's inputs, the
  viewport's size), it fails when more than `max_mismatch` of the pixels differ by more than 16 of 255.
- A step that cannot run (no element, nothing to click) is a `runtime_errors` failure at its tick.

## The call

```json
{"op": "interactive.play", "params": {"project": "site.zip", "engine": "web", "input_script": "play.json"},
 "inputs": ["site.zip", "play.json", "signed_up.png"]}
```

`out/metrics.json` holds the verdict. Blockers: `determinism`, `softlocks` (`stall_ticks` with a step going in and the
page unchanged), `runtime_errors`, `dom_assertions` and `reference_diff`. `out/play_log.jsonl` has each tick's state
(the document's hash, scroll, title, focus) and what each assertion read.

## The loop

1. Write the page and the script together; assert what a person would check, not implementation details.
2. Run it without references first. Look at `out/checkpoints/` and keep the frames that are right as references.
3. After every change, play again with the references. A `dom_assertions` failure names the selector, the tick and
   what was read; a `reference_diff` failure names the checkpoint and the share of pixels off.
4. A `determinism` failure means the page reads something the player does not drive (a `fetch`, a `Date` taken in a
   worker, a CSS animation that is not cut): remove it.

## Limits

The web engine runs on an image whose bake passed both of its smoke cases (the game and the page); elsewhere the call
is refused `NOT_IN_IMAGE`. Workers, `<video>` playback and the network are not driven by the player's clock.

## Choosing and checking image components

Use `inkjs` to compile and step through a branching script. Record the choices and state at each branch. If replay reaches a different ending, compare the first divergent variable and the seed before changing the prose.
