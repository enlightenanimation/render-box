# SVG spot illustration in the bold pop style

Method · `method:illustration-bold-pop`

Bold pop-geometric SVG spots: navy outline on every shape, solid navy extrusions stepping down-right, saturated flat fills textured with navy hatching and dots, a dense cluster of chunky props around one slim character.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/illustration/illustration-bold-pop/SKILL.md
- Also called: extruded shapes, pop geometric, spot illustration, svg illustration

## When to use

A product moment (error, empty state, onboarding, launch) needs an original illustration in the bold pop look.

## Decide

Choose bold pop for loud dense object clusters; outlined-cartoon for thin outlines without extrusions.

## Inputs

Subject and action brief, the style's palette and line-weight table, generator kit.

## Method

Write a brief naming the subject and one action; pick figure and hero prop; build the card with the skill's seeded SVG generator kit (never hand-edit the SVG); block shapes first and render; add navy outlines, extrusions with depth by object size, hatch and dot textures, and solve elbows and knees with two-bone IK so hands trace to shoulders; render to PNG with the bundled script; zoom hands, face and contacts at 4-8x; critique on the five craft criteria; fix in the generator and repeat (three or four rounds is normal).

## Expected artifact

A 480x360 SVG card and PNG render.

## Check

Render at 1x and zoomed 4-8x; thumb-side proof on every hand; five-criteria critique against the style rules.

## Failure clue

Extrusions stepping the wrong way, hands not connected to shoulders, cluttered unreadable cluster.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/illustration/illustration-bold-pop/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`)
- requires [resvg](../tool/resvg.md) (`tool:resvg`)
- uses [svg.render](../op/svg.render.md) (`op:svg.render`)
- uses [Zoomed render and five-criteria critique for SVG spot illustrations](../verifier/svg-spot-illustration-zoom-and-critique.md) (`verifier:svg-spot-illustration-zoom-and-critique`)

## Linked from

- [Zoomed render and five-criteria critique for SVG spot illustrations](../verifier/svg-spot-illustration-zoom-and-critique.md) (`verifier:svg-spot-illustration-zoom-and-critique`) verifies this
