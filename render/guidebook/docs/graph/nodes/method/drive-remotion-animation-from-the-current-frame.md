# Drive Remotion animation from the current frame

Method · `method:drive-remotion-animation-from-the-current-frame`

In Remotion, compute every animated value from the current frame with interpolate and easing, time everything in fps units, keep values inline so Studio can edit them, and render headless by composition id.

- Source: https://github.com/remotion-dev/skills/blob/95b307d6c8b2de01548b5c8f8a1e396c18c83bbd/skills/remotion-markup/SKILL.md
- First published 2026-01-19 (day; repository created on GitHub) · [source](https://api.github.com/repos/remotion-dev/skills)
- Also called: remotion animation, useCurrentFrame interpolate

## When to use

An agent writes or edits a Remotion composition that must render the same offline as in preview.

## Decide

Use frame-driven interpolate, never CSS transitions or Tailwind animation classes.

## Inputs

Composition brief, assets in public/, fps from useVideoConfig.

## Method

Subscribe to the frame in the smallest component; express timings as seconds times fps on the JSX node; use interpolate with clamped extrapolation and bezier or spring easing; prefer scale, translate and rotate properties; reference files with staticFile; render with npx remotion render <id> out.mp4 and JSON props; pass the licence key only when one exists.

## Expected artifact

An MP4 or still rendered by the bundled browser.

## Check

Render a still at several frames and compare with Studio preview at the same frames; list compositions to confirm the id.

## Failure clue

Animations frozen or jumping in the render because they relied on CSS transitions or wall-clock time.

## Provenance

repo:remotion-dev/skills skills/remotion-markup/SKILL.md; remotion-render/SKILL.md; remotion-interactivity/SKILL.md

## Links

- alternative to [render-box-timefunc](../skill/render-box-timefunc.md) (`skill:render-box-timefunc`): React and Remotion instead of a HyperFrames page
- part of [Remotion agent skills](../repo/remotion-dev--skills.md) (`repo:remotion-dev/skills`): method:drive-remotion-animation-from-the-current-frame provenance names 'remotion dev skills'
- requires [Remotion](../tool/remotion.md) (`tool:remotion`): method:drive-remotion-animation-from-the-current-frame method names 'remotion'
