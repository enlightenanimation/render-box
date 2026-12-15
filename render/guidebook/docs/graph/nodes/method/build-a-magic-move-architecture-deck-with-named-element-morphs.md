# Build a Magic Move architecture deck with named element morphs

Method · `method:build-a-magic-move-architecture-deck-with-named-element-morphs`

Draw every slide as a diagram seen through a camera; elements shared by two slides carry the same name so they morph and fly instead of cross-fading; pick one of four styles from rendered samples before building the deck as one offline HTML file and optional video.

- Source: https://github.com/minimax-ai/mcode-stack/blob/0db1b4fb3b6270e173080d87b72c28516b299ddd/stacks/youfang/skills/magic-move-deck/SKILL.md
- First published 2026-10-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/MiniMax-AI/mcode-stack)
- Also called: animated diagram slides, architecture walkthrough deck, keynote morph, magic move

## When to use

A technical talk needs an animated architecture or flow walkthrough rather than bullet slides.

## Decide

Samples first, whole deck after the user picks; content only from the diagrams; same concept, same name across overview and detail.

## Inputs

Storyline (3-8 topics with three spotlights each), concept-to-colour-slot binding, chosen style.

## Method

Plan the storyline overview, focus, detail, spotlights per topic; lock colour slots per concept; draw one representative detail diagram and render it in all four styles as samples; after the pick, draw the rest using only template helpers and constants; build the deck, which exports each shape and text and pairs matches by name; snapshot and render video.

## Expected artifact

One 1920x1080 offline HTML deck and a 1080p or 4K video.

## Check

Shared elements morph rather than fade; no text overflow in any style; screenshots per slide reviewed.

## Failure clue

Different names for one concept breaking the morph, elements drawn outside helpers missing from the deck.

## Provenance

MiniMax-AI/mcode-stack stacks/youfang/skills/magic-move-deck/SKILL.md, examples/rag-assistant

## Links

- part of [mcode-stack](../repo/minimax-ai--mcode-stack.md) (`repo:minimax-ai/mcode-stack`): method:build-a-magic-move-architecture-deck-with-named-element-morphs provenance names 'minimax ai mcode stack'
- uses [HTML](../format/html.md) (`format:html`): method:build-a-magic-move-architecture-deck-with-named-element-morphs summary names 'html'
