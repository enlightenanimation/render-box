# Render a seekable HTML motion film frame by frame

Method · `method:render-a-seekable-html-motion-film-frame-by-frame`

Build a motion-graphics film as an HTML page whose every element is a pure function of time t, plan it on a beat map, approve four stills, render frames in parallel headless browsers, encode with a frame-count check and synthesize sound on exact frames.

- Source: https://github.com/howseen-ai/claude-motion-design/blob/3d90d349ef3fdde9b7e89de4df4a2159c9e8697f/skill/motion-design/SKILL.md
- First published 2026-09-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/howseen-ai/claude-motion-design)
- Also called: HTML to video, beat map, code motion design, seek(t) engine

## When to use

A promo or launch film from a prompt, with no After Effects.

## Decide

Every scene on a beat and the music drop on the key visual; nothing frozen except the final hold; separate read-only motion and design critics that default to reject.

## Inputs

Brief, music BPM, assets (stock, icons, logos).

## Method

Write the beat map; render four stills and look; build shots as registered tables so several agents can build shot groups in parallel; scan for one-frame outliers; render frame ranges in parallel; encode and check frame count; synthesize SFX and music to frames and normalize to the target loudness; run critics; apply a fixes file; re-render.

## Expected artifact

An mp4 plus the reproducible film folder.

## Check

Frame count equals planned frames; loudness on target; critics pass.

## Failure clue

Settles keyed in coarse steps, frozen frames mid-film, placeholder icons, fabricated on-screen data.

## Provenance

claude-motion-design skill/motion-design/SKILL.md

## Links

- alternative to [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): Hand-built seek(t) page engine instead of the HyperFrames framework.
- part of [claude-motion-design](../repo/howseen-ai--claude-motion-design.md) (`repo:howseen-ai/claude-motion-design`): method:render-a-seekable-html-motion-film-frame-by-frame provenance names 'claude motion design'
