# SVG spot illustration in the flat style

Method · `method:illustration-flat`

Flat outline-free SVG cards: slim long-limbed people (head about 1:7) with big hands and white sneakers, thin white fold strokes as the only shading, navy for hair and shoes, sparse confetti and no ground line.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/illustration/illustration-flat/SKILL.md
- Also called: confetti, flat vector, spot illustration, svg illustration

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

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`)
- requires [resvg](../tool/resvg.md) (`tool:resvg`)
- uses [svg.render](../op/svg.render.md) (`op:svg.render`)
- uses [Zoomed render and five-criteria critique for SVG spot illustrations](../verifier/svg-spot-illustration-zoom-and-critique.md) (`verifier:svg-spot-illustration-zoom-and-critique`)
