# SVG spot illustration in the framed panel style

Method · `method:illustration-framed-panel`

Framed-panel cartoon SVG cards: a pastel card with a navy-framed violet panel, outline clouds and a lavender floor band, corner brackets, UI bubbles and bushes breaking out over the frame, and a semi-real thin-outlined character.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/illustration/illustration-framed-panel/SKILL.md
- Also called: framed panel, pastel card, spot illustration, svg illustration

## When to use

A product moment (error, empty state, onboarding, launch) needs an original illustration in the framed panel look.

## Decide

Choose framed panel when the scene needs a stage; outlined-cartoon for frameless big-headed characters.

## Inputs

Subject and action brief, the style's palette and line-weight table, generator kit.

## Method

Write a brief naming the subject and one action; pick figure and hero prop; build the card with the skill's seeded SVG generator kit (never hand-edit the SVG); block shapes first and render; add the framed panel stage, break-out bubbles and bushes, thin 1.25 px navy outlines and muted fills; render to PNG with the bundled script; zoom hands, face and contacts at 4-8x; critique on the five craft criteria; fix in the generator and repeat (three or four rounds is normal).

## Expected artifact

A 480x360 SVG card and PNG render.

## Check

Render at 1x and zoomed 4-8x; thumb-side proof on every hand; five-criteria critique against the style rules.

## Failure clue

Typing hands without thumbs, elements failing to break the frame.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/illustration/illustration-framed-panel/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`)
- requires [resvg](../tool/resvg.md) (`tool:resvg`)
- uses [svg.render](../op/svg.render.md) (`op:svg.render`)
- uses [Zoomed render and five-criteria critique for SVG spot illustrations](../verifier/svg-spot-illustration-zoom-and-critique.md) (`verifier:svg-spot-illustration-zoom-and-critique`)
