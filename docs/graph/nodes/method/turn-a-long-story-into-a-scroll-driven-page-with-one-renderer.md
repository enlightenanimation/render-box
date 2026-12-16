# Turn a long story into a scroll-driven page with one renderer

Method · `method:turn-a-long-story-into-a-scroll-driven-page-with-one-renderer`

Map an article or product story to a scroll narrative: read the whole source, write a story map and style bible, then pick exactly one renderer (scrubbed video, real-time Three.js world, or semantic HTML/SVG) with normalized reversible progress.

- Source: https://github.com/mengto/skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/SCREENSHOTS.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: pinned scroll stage, scroll scrub, scroll storytelling, scrollytelling
- 'scroll storytelling' also names, in rank order: `method:cinematic-scroll-storytelling`
- 'scrollytelling' also names, in rank order: `skill:render-box-interactive-piece`, `method:build-a-pop-up-papercraft-scrollytelling-diorama`, `method:draw-a-scroll-story-as-a-pure-function-of-scroll-position`

## When to use

Long-form content should become a cinematic scroll experience.

## Decide

Choose one rendering mode per page; keep progress normalized and seeking reversible; preserve semantic text and reduced-motion reading.

## Inputs

Source text, assets, chosen mode.

## Method

Read the full source and write beats with what each scroll range shows. Fix a style bible. Build a pinned or sticky stage mapping scroll to 0..1 progress. Render video frames, a 3D camera path or DOM states from that progress, with media preloading. Provide a static fallback and verify scrubbing both directions.

## Expected artifact

A scroll page whose every beat is reachable forward and backward.

## Check

Scrub up and down; check reduced-motion and no-JS reading.

## Failure clue

States that only play forward, jank from unloaded media, unreadable text without motion.

## Provenance

mengto/skills agent-skills/web-design/scroll-world-storytelling and scroll-scrubbed-* SKILL.md files

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:turn-a-long-story-into-a-scroll-driven-page-with-one-renderer provenance names 'mengto skills'
- uses [Build a scroll-scrubbed fly-through from dive and connector clips](build-a-scroll-scrubbed-fly-through-from-dive-and-connector-clips.md) (`method:build-a-scroll-scrubbed-fly-through-from-dive-and-connector-clips`): method:turn-a-long-story-into-a-scroll-driven-page-with-one-renderer provenance names 'scroll world'
