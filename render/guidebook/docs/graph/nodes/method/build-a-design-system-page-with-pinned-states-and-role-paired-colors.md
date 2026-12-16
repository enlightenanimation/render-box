# Build a design system page with pinned states and role-paired colours

Method · `method:build-a-design-system-page-with-pinned-states-and-role-paired-colors`

Document a component library as foundations, then components, then compositions; show colours as surface and foreground pairs with measured contrast; render hover, focus and pressed side by side; and check every installed component appears.

- Source: https://github.com/leduardo99/diorama/blob/37324f92d0916ef6d5cf9ad272a89182a7b8a3f1/.claude/skills/shadcn/design-system-page.md
- First published 2026-10-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/leduardo99/diorama)
- Also called: component showcase, design system page, shadcn showcase, state matrix
- 'state matrix' also names, in rank order: `method:render-a-component-in-every-reachable-state-on-a-scratch-page`

## When to use

A UI kit (for example shadcn components) needs a reviewable showcase page.

## Decide

Primitives get a variant by state matrix, composed components a typical example; no exhaustive combinations; real content, no lorem ipsum.

## Inputs

Installed component folder, theme tokens, brand voice.

## Method

Order the page foundations, components, compositions; per colour role show surface with its foreground and contrast; open each component with its typical case, then variants, shared axes and pinned states; include long, empty, error and loading cases; run the coverage script listing installed components no showcase file imports.

## Expected artifact

A showcase page and a clean coverage report.

## Check

Coverage script exits 0; contrast pairs meet AA; states visible without interaction.

## Failure clue

Palette swatches without foregrounds, state names inside components, unshown components.

## Provenance

leduardo99/diorama .claude/skills/shadcn/{design-system-page.md,scripts/showcase-coverage.mjs}

## Links

- part of [diorama](../repo/leduardo99--diorama.md) (`repo:leduardo99/diorama`): method:build-a-design-system-page-with-pinned-states-and-role-paired-colors provenance names 'leduardo99 diorama'
- uses [HTML](../format/html.md) (`format:html`): read in leduardo99/diorama at 37324f92d091: .claude/skills/shadcn/assets/showcase/color-pair.tsx names 'html'
