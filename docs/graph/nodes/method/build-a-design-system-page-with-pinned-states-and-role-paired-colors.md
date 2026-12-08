# Build a design system page with pinned states and role-paired colours

Method · `method:build-a-design-system-page-with-pinned-states-and-role-paired-colors`

Document a component library as foundations, then components, then compositions; show colours as surface and foreground pairs with measured contrast; render hover, focus and pressed side by side; and check every installed component appears.

- Also called: component showcase, design system page, shadcn showcase, state matrix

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

- part of [diorama](../repo/leduardo99--diorama.md) (`repo:leduardo99/diorama`)
- uses [HTML](../format/html.md) (`format:html`)
