# SVG spot illustration in the grainy gouache style

Method · `method:illustration-grainy-gouache`

Cosy animal SVG scenes in a grainy gouache, risograph-like look: outline-free shapes with soft gradient shading, dark multiply grain gathering at edges, a pooled chalky shadow, glossy eyes and autumn leaves on a hot-pink card.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/illustration/illustration-grainy-gouache/SKILL.md
- Also called: gouache, grain texture, risograph, spot illustration, svg illustration

## When to use

A product moment (error, empty state, onboarding, launch) needs an original illustration in the grainy gouache look.

## Decide

Choose gouache for warm textured animal scenes; flat for clean untextured vector.

## Inputs

Subject and action brief, the style's palette and line-weight table, generator kit.

## Method

Write a brief naming the subject and one action; pick figure and hero prop; build the card with the skill's seeded SVG generator kit (never hand-edit the SVG); block shapes first and render; add gradient shading darker at edges, edge-gathered grain via filters, pooled shadow and glossy star-highlight eyes; render to PNG with the bundled script; zoom hands, face and contacts at 4-8x; critique on the five craft criteria; fix in the generator and repeat (three or four rounds is normal).

## Expected artifact

A 480x360 SVG card and PNG render.

## Check

Render at 1x and zoomed 4-8x; thumb-side proof on every hand; five-criteria critique against the style rules.

## Failure clue

Grain uniform instead of edge-weighted, flat unshaded forms.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/illustration/illustration-grainy-gouache/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`)
- requires [resvg](../tool/resvg.md) (`tool:resvg`)
- uses [svg.render](../op/svg.render.md) (`op:svg.render`)
- uses [Zoomed render and five-criteria critique for SVG spot illustrations](../verifier/svg-spot-illustration-zoom-and-critique.md) (`verifier:svg-spot-illustration-zoom-and-critique`)
