# SVG spot illustration in the ink sketch style

Method · `method:illustration-ink-sketch`

Hand-inked cartoon critters and objects: thick brush-pen outlines that swell, taper and break, loose marker and watercolour fills slipping past the line, diagonal hatching, googly eyes and ink flecks.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/illustration/illustration-ink-sketch/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: brush pen, googly eyes, ink sketch, spot illustration, svg illustration
- 'spot illustration' also names, in rank order: `method:illustration-bold-pop`, `method:illustration-flat`, `method:illustration-flat-with-black`, `method:illustration-framed-panel`, `method:illustration-grainy-gouache`, `method:illustration-halftone-line`, `method:illustration-isometric-mono`, `method:illustration-line-interior`, `method:illustration-one-line`, `method:illustration-outlined-cartoon`, `method:illustration-teal-spot`
- 'svg illustration' also names, in rank order: `method:illustration-bold-pop`, `method:illustration-flat`, `method:illustration-flat-with-black`, `method:illustration-framed-panel`, `method:illustration-grainy-gouache`, `method:illustration-halftone-line`, `method:illustration-isometric-mono`, `method:illustration-line-interior`, `method:illustration-one-line`, `method:illustration-outlined-cartoon`

## When to use

A product moment (error, empty state, onboarding, launch) needs an original illustration in the ink sketch look.

## Decide

Choose ink sketch for critters and objects carrying the metaphor; outlined-cartoon for clean even outlines on people.

## Inputs

Subject and action brief, the style's palette and line-weight table, generator kit.

## Method

Write a brief naming the subject and one action; pick figure and hero prop; build the card with the skill's seeded SVG generator kit (never hand-edit the SVG); block shapes first and render; add variable-width broken brush strokes, offset loose fills and hatching for shadow; render to PNG with the bundled script; zoom hands, face and contacts at 4-8x; critique on the five craft criteria; fix in the generator and repeat (three or four rounds is normal).

## Expected artifact

A 480x360 SVG card and PNG render.

## Check

Render at 1x and zoomed 4-8x; thumb-side proof on every hand; five-criteria critique against the style rules.

## Failure clue

Even mechanical strokes, fills locked exactly inside lines.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/illustration/illustration-ink-sketch/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:illustration-ink-sketch provenance names 'mengto skills'
- uses [Zoomed render and five-criteria critique for SVG spot illustrations](../verifier/svg-spot-illustration-zoom-and-critique.md) (`verifier:svg-spot-illustration-zoom-and-critique`): read in mengto/skills at 6f5ed48224e2: agent-skills/illustration/illustration-ink-sketch/demo/index.html, agent-skills/illustration/illustration-ink-sketch/demo/preview.jpg
