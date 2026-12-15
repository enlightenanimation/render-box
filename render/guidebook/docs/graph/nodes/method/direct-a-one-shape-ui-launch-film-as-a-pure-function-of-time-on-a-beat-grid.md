# Direct a one-shape UI launch film as a pure function of time on a beat grid

Method · `method:direct-a-one-shape-ui-launch-film-as-a-pure-function-of-time-on-a-beat-grid`

Make a product launch film as one HTML page where every style is computed from t in a seek function: a single UI shape morphs through 8-12 product states without cuts, a cursor drives each change, springs shape motion, and events land on a measured music beat grid.

- Source: https://github.com/abubakrchan/product-launch-motion/blob/edbfb105382f21507bad895d8b5f6e0faa67487c/SKILL.md
- First published 2026-07-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/AbubakrChan/product-launch-motion)
- Also called: UI motion reel, beat synced UI animation, one shape morph, product launch motion, seek(t) render
- 'product launch motion' also names, in rank order: `repo:abubakrchan/product-launch-motion`

## When to use

A launch film, UI reel or logo sting must be rendered to MP4 from code.

## Decide

Pick the soundtrack first; morph rather than cut; one accent or the brand system; the agent directs and logs its creative decisions for later veto.

## Inputs

The 8-12 UI states, brand assets, a licensed ~120 BPM track.

## Method

1) Analyse the track for a beat grid; start on a downbeat and place the drop on the product's big moment. 2) Build one square HTML file whose seek(t) sets every property from time: no CSS transitions, timers or carried state. 3) One shape changes size, radius and colour; content swaps under a short blur with text exiting early. 4) Closed-form damped springs with tiny overshoot; leading and trailing edges on different springs. 5) Cursor clicks and drags cause each change; camera zooms so each state fills the frame. 6) Synthesize UI sounds and place them on the kick peaks. 7) For loops, the last frame equals the first. 8) Capture frames headless and mux.

## Expected artifact

MP4 (and preview stills) rendered frame-exact from the seekable page.

## Check

Seeking to any t twice gives identical frames; something changes on every beat; no empty frames.

## Failure clue

Template look; CSS transitions that make capture non-deterministic; text overlap during morphs; a loop that stutters.

## Provenance

https://github.com/AbubakrChan/product-launch-motion/tree/edbfb105382f21507bad895d8b5f6e0faa67487c/SKILL.md ; references/prompts.md

## Links

- alternative to [Build browser motion graphics that move like video, not slides](build-browser-motion-graphics-that-move-like-video-not-slides.md) (`method:build-browser-motion-graphics-that-move-like-video-not-slides`): UI-state morphing driven by a cursor on a beat grid, not camera-moved scenes
- part of [product-launch-motion](../repo/abubakrchan--product-launch-motion.md) (`repo:abubakrchan/product-launch-motion`): method:direct-a-one-shape-ui-launch-film-as-a-pure-function-of-time-on-a-beat-grid provenance names 'abubakrchan product launch motion'
