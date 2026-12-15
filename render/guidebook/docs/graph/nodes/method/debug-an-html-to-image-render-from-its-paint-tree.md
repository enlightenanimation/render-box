# Debug an HTML-to-image render from its paint tree and dropped declarations

Method · `method:debug-an-html-to-image-render-from-its-paint-tree`

When a browserless HTML/JSX render differs from the browser, reproduce at a fixed size, print the paint tree of boxes and text runs with their rectangles, and read the list of CSS the renderer ignored before editing the template.

- Source: https://github.com/kane50613/takumi/blob/ff33d6d5ca6320e387c0236da664d65713cc9a2a/.agents/skills/takumi-debug/SKILL.md
- First published 2025-06-01 (day; repository created on GitHub) · [source](https://api.github.com/repos/kane50613/takumi)
- Also called: og image wrong layout, paint tree, satori debugging, takumi paint

## When to use

An image or PDF rendered without a browser has a missing, misplaced or wrongly styled element.

## Decide

Locate the wrong node from the renderer's own layout data instead of guessing from pixels; check every declaration on that node against the supported-property reference.

## Inputs

The template; the exact width, height, CSS and fonts of the real render.

## Method

Render one fixed-size input that shows the difference. Dump the paint tree (node type, element, class, bounds); find the node with wrong bounds or missing text. Read the ignored-declarations list (unknown property, invalid value, unknown at-rule) and match it against that node. Look up each property the node uses. Only then compare with the same markup in Chromium; fix the template or report a renderer gap.

## Expected artifact

A named wrong node, the declaration responsible, and a fixed template.

## Check

After the fix the paint tree shows the node at the intended rectangle and the ignored list is empty for it.

## Failure clue

Remote images painting as missing in the paint dump; a style silently dropped as unknown; editing CSS blindly from screenshots.

## Provenance

kane50613/takumi .agents/skills/takumi-debug/SKILL.md @ff33d6d5

## Links

- part of [takumi](../repo/kane50613--takumi.md) (`repo:kane50613/takumi`): method:debug-an-html-to-image-render-from-its-paint-tree provenance names 'kane50613 takumi'
