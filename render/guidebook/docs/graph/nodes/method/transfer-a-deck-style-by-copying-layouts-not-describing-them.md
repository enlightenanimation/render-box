# Transfer a deck's style by copying its layouts, not describing them

Method · `method:transfer-a-deck-style-by-copying-layouts-not-describing-them`

To make new content look like an existing deck, duplicate the source page whose layout fits and rewrite the copy element by element; describing palette and fonts to a generator does not carry them over.

- Source: https://github.com/thu-maic/openmaic/blob/1e614b3d203abe1058fa049a56866b15d201429c/CHANGELOG.md
- First published 2026-03-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/THU-MAIC/OpenMAIC)
- Also called: deck restyle, style transfer slides, template clone

## When to use

A user supplies a deck (or a teacher's recordings) and wants new material in that look or delivery style.

## Decide

Copy-then-refine for every page that must match; generation only for pages with no matching layout. For teaching style, extract delivery evidence and keep it apart from factual source.

## Inputs

Imported deck pages with exact element JSON; outline of the new course.

## Method

Catalogue the source layouts; assign one per outline entry; duplicate it; read the copy's exact source (colours, font names, inline styles, geometry); rewrite each content slot with a full-fidelity element patch; never use whole-block text setters that drop inline style.

## Expected artifact

New pages whose palette, typography and page division match the source deck.

## Check

Source hex values and font names actually appear in the new pages; tables carry no leftover old-subject text.

## Failure clue

Pages re-rolled by a generator show the house look; whole-block edits flatten title size and colour.

## Provenance

thu-maic/openmaic skills/agent-runtime/style-clone, page-clone, teacher-style-clone SKILL.md

## Links

- part of [OpenMAIC](../repo/thu-maic--openmaic.md) (`repo:thu-maic/openmaic`): method:transfer-a-deck-style-by-copying-layouts-not-describing-them provenance names 'thu maic openmaic'
