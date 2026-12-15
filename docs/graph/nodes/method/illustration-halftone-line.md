# SVG spot illustration in the halftone line style

Method · `method:illustration-halftone-line`

Black-and-white editorial SVG spots: a confident slightly wobbly black line with open contours, greys made only of halftone dots clipped to shapes, a few solid black masses, and warm off-white paper.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/illustration/illustration-halftone-line/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: editorial line, halftone, spot illustration, stipple, svg illustration
- 'halftone' also names, in rank order: `style:dither-halftone-ascii-and-1-bit`, `op:image.dither`, `method:turn-an-image-into-shaped-halftone-dots`
- 'spot illustration' also names, in rank order: `method:illustration-bold-pop`, `method:illustration-flat`, `method:illustration-flat-with-black`, `method:illustration-framed-panel`, `method:illustration-grainy-gouache`, `method:illustration-ink-sketch`, `method:illustration-isometric-mono`, `method:illustration-line-interior`, `method:illustration-one-line`, `method:illustration-outlined-cartoon`, `method:illustration-teal-spot`
- 'stipple' also names, in rank order: `style:pen-and-ink-and-engraving`, `style:pen-and-ink-and-engraving/stippling`
- 'svg illustration' also names, in rank order: `method:illustration-bold-pop`, `method:illustration-flat`, `method:illustration-flat-with-black`, `method:illustration-framed-panel`, `method:illustration-grainy-gouache`, `method:illustration-ink-sketch`, `method:illustration-isometric-mono`, `method:illustration-line-interior`, `method:illustration-one-line`, `method:illustration-outlined-cartoon`

## When to use

A product moment (error, empty state, onboarding, launch) needs an original illustration in the halftone line look.

## Decide

Choose halftone line for calm monochrome editorial; one-line for a continuous line with offset colour.

## Inputs

Subject and action brief, the style's palette and line-weight table, generator kit.

## Method

Write a brief naming the subject and one action; pick figure and hero prop; build the card with the skill's seeded SVG generator kit (never hand-edit the SVG); block shapes first and render; add open contours with seeded wobble, a compiler that turns tone tags into clipped dot fills, and three to five solid black masses; render to PNG with the bundled script; zoom hands, face and contacts at 4-8x; critique on the five craft criteria; fix in the generator and repeat (three or four rounds is normal).

## Expected artifact

A 480x360 SVG card and PNG render.

## Check

Render at 1x and zoomed 4-8x; thumb-side proof on every hand; five-criteria critique against the style rules.

## Failure clue

Closed contours that look traced, too many black masses.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/illustration/illustration-halftone-line/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:illustration-halftone-line provenance names 'mengto skills'
- uses [Zoomed render and five-criteria critique for SVG spot illustrations](../verifier/svg-spot-illustration-zoom-and-critique.md) (`verifier:svg-spot-illustration-zoom-and-critique`): read in mengto/skills at 6f5ed48224e2: agent-skills/illustration/illustration-halftone-line/demo/index.html, agent-skills/illustration/illustration-halftone-line/demo/preview.jpg
