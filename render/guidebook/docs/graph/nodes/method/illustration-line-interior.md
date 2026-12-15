# SVG spot illustration in the line interior style

Method · `method:illustration-line-interior`

Airy room or terrace scenes with slim realistic people at small scale: thin uniform indigo outline around mostly white fills, flat accents under 7% of the card, pale lavender background decor and a long floor line.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/illustration/illustration-line-interior/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: editorial rooms, line art interior, spot illustration, svg illustration
- 'spot illustration' also names, in rank order: `method:illustration-bold-pop`, `method:illustration-flat`, `method:illustration-flat-with-black`, `method:illustration-framed-panel`, `method:illustration-grainy-gouache`, `method:illustration-halftone-line`, `method:illustration-ink-sketch`, `method:illustration-isometric-mono`, `method:illustration-one-line`, `method:illustration-outlined-cartoon`, `method:illustration-teal-spot`
- 'svg illustration' also names, in rank order: `method:illustration-bold-pop`, `method:illustration-flat`, `method:illustration-flat-with-black`, `method:illustration-framed-panel`, `method:illustration-grainy-gouache`, `method:illustration-halftone-line`, `method:illustration-ink-sketch`, `method:illustration-isometric-mono`, `method:illustration-one-line`, `method:illustration-outlined-cartoon`

## When to use

A product moment (error, empty state, onboarding, launch) needs an original illustration in the line interior look.

## Decide

Choose line interior for calm whole-room scenes; outlined-cartoon for big heads and bold fills.

## Inputs

Subject and action brief, the style's palette and line-weight table, generator kit.

## Method

Write a brief naming the subject and one action; pick figure and hero prop; build the card with the skill's seeded SVG generator kit (never hand-edit the SVG); block shapes first and render; add uniform 1.4 px indigo outlines, accent budget under 7%, open-outline hands and leaning weight-shifted poses; render to PNG with the bundled script; zoom hands, face and contacts at 4-8x; critique on the five craft criteria; fix in the generator and repeat (three or four rounds is normal).

## Expected artifact

A 480x360 SVG card and PNG render.

## Check

Render at 1x and zoomed 4-8x; thumb-side proof on every hand; five-criteria critique against the style rules.

## Failure clue

Bolt-upright clip-art poses, dark wedges at wrists from closed outlines.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/illustration/illustration-line-interior/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:illustration-line-interior provenance names 'mengto skills'
- uses [Zoomed render and five-criteria critique for SVG spot illustrations](../verifier/svg-spot-illustration-zoom-and-critique.md) (`verifier:svg-spot-illustration-zoom-and-critique`): read in mengto/skills at 6f5ed48224e2: agent-skills/illustration/illustration-line-interior/demo/index.html, agent-skills/illustration/illustration-line-interior/demo/preview.jpg
