# SVG spot illustration in the flat style

Method · `method:illustration-flat`

Flat outline-free SVG cards: slim long-limbed people (head about 1:7) with big hands and white sneakers, thin white fold strokes as the only shading, navy for hair and shoes, sparse confetti and no ground line.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/illustration/illustration-flat/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: confetti, flat vector, spot illustration, svg illustration
- 'confetti' also names, in rank order: `style:memphis-design`
- 'flat vector' also names, in rank order: `style:flat-vector`
- 'spot illustration' also names, in rank order: `method:illustration-bold-pop`, `method:illustration-flat-with-black`, `method:illustration-framed-panel`, `method:illustration-grainy-gouache`, `method:illustration-halftone-line`, `method:illustration-ink-sketch`, `method:illustration-isometric-mono`, `method:illustration-line-interior`, `method:illustration-one-line`, `method:illustration-outlined-cartoon`, `method:illustration-teal-spot`
- 'svg illustration' also names, in rank order: `method:illustration-bold-pop`, `method:illustration-flat-with-black`, `method:illustration-framed-panel`, `method:illustration-grainy-gouache`, `method:illustration-halftone-line`, `method:illustration-ink-sketch`, `method:illustration-isometric-mono`, `method:illustration-line-interior`, `method:illustration-one-line`, `method:illustration-outlined-cartoon`

## When to use

A product moment (error, empty state, onboarding, launch) needs an original illustration in the flat look.

## Decide

Choose flat for light unshaded scenes; flat-with-black for black masses; outlined-cartoon for inked outlines.

## Inputs

Subject and action brief, the style's palette and line-weight table, generator kit.

## Method

Write a brief naming the subject and one action; pick figure and hero prop; build the card with the skill's seeded SVG generator kit (never hand-edit the SVG); block shapes first and render; add unshaded flat shapes with white fold strokes, flip parameters for facing direction and at most seven confetti pieces kept clear of the figure; render to PNG with the bundled script; zoom hands, face and contacts at 4-8x; critique on the five craft criteria; fix in the generator and repeat (three or four rounds is normal).

## Expected artifact

A 480x360 SVG card and PNG render.

## Check

Render at 1x and zoomed 4-8x; thumb-side proof on every hand; five-criteria critique against the style rules.

## Failure clue

Confetti crowding the figure or under shoes, wrong facing after flips.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/illustration/illustration-flat/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:illustration-flat provenance names 'mengto skills'
- uses [Zoomed render and five-criteria critique for SVG spot illustrations](../verifier/svg-spot-illustration-zoom-and-critique.md) (`verifier:svg-spot-illustration-zoom-and-critique`): read in mengto/skills at 6f5ed48224e2: agent-skills/illustration/illustration-flat/demo/index.html, agent-skills/illustration/illustration-flat/demo/preview.jpg
