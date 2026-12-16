# Copy a fixed-canvas deck scaffold and fit it by transform

Method · `method:copy-a-fixed-canvas-deck-scaffold-and-fit-it-by-transform`

Give the model a literal 1920x1080 deck skeleton to copy verbatim: one stage scaled by translate+scale from the top-left, only the active slide visible, controls outside the stage, and a fixed keyboard, wheel and touch contract.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/packages/contracts/src/prompts/deck-framework.ts
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: deck runtime, html deck, slide scaffold

## When to use

An agent writes HTML slide decks and each regeneration reintroduces scaling, focus or arrow-key bugs.

## Decide

Freeze the runtime (fit, navigation, counter, print rules) as a skeleton the model must not rewrite; let it change only slide content and theme tokens.

## Inputs

Slide content, theme tokens, the skeleton HTML.

## Method

1) Inject the skeleton and a directive stating which parts are fixed. 2) Stage is a fixed 1920x1080 box; fit() computes scale and translation on resize with transform-origin top-left; no extra flex or grid centering around it. 3) Slides are sections; toggle an active class. 4) Navigation: arrows, PageUp/Down, Space, Home/End; ignore events from inputs; one slide per accumulated wheel gesture; horizontal swipe over about 50px. 5) Prev/next and counter sit outside the scaled stage.

## Expected artifact

A single-file HTML deck that previews correctly inside an iframe and prints one slide per page.

## Check

Resize the preview: the stage stays centred and unclipped; each navigation input moves exactly one slide; a trackpad gesture does not overshoot.

## Failure clue

Stage drifts off-screen inside the iframe (double centering); arrow keys swallowed by the host; a single swipe skips several slides.

## Provenance

nexu-io/open-design packages/contracts/src/prompts/deck-framework.ts and design-templates/AGENTS.md @cfd8c4fa

## Links

- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:copy-a-fixed-canvas-deck-scaffold-and-fit-it-by-transform provenance names 'nexu io open design'
- uses [HTML](../format/html.md) (`format:html`): method:copy-a-fixed-canvas-deck-scaffold-and-fit-it-by-transform trigger names 'html'
