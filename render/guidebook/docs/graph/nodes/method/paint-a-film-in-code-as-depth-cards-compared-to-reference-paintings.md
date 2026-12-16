# Paint a film in code as depth cards compared with reference paintings

Method · `method:paint-a-film-in-code-as-depth-cards-compared-to-reference-paintings`

Draw every element procedurally (WebGL fields, Canvas2D brushwork) as flat cards at a depth in a fixed design space, move a camera through them for parallax, and compare rendered stills with reference paintings that are never drawn into the film.

- Source: https://github.com/Leonxlnx/shanshui/blob/b5357c0a7dbbadff1692b775432375d5f5447599/docs/ENGINE.md
- First published 2026-10-19 (day; repository created on GitHub) · [source](https://api.github.com/repos/Leonxlnx/shanshui)
- Also called: code painted film, ink landscape, parallax cards

## When to use

A painterly film must be made from code without image assets.

## Decide

References are for comparison only; layers sit at rest exactly where placed.

## Inputs

Reference paintings, element generators, timeline.

## Method

Build element generators; compose each scene as cards with depth and rest rects; set the timeline and transitions; render stills and compare to references; render the film with a warm GPU daemon.

## Expected artifact

MP4 film and comparison stills.

## Check

Stills match reference composition; parallax is consistent with depth.

## Failure clue

Loading a reference as texture breaks the code-only rule.

## Provenance

https://github.com/Leonxlnx/shanshui/blob/b5357c0a7dbbadff1692b775432375d5f5447599/docs/ENGINE.md; https://github.com/Leonxlnx/shanshui/blob/b5357c0a7dbbadff1692b775432375d5f5447599/README.md

## Links

- part of [shanshui](../repo/leonxlnx--shanshui.md) (`repo:leonxlnx/shanshui`): method:paint-a-film-in-code-as-depth-cards-compared-to-reference-paintings provenance names 'leonxlnx shanshui'
- uses [MP4](../format/mp4.md) (`format:mp4`): method:paint-a-film-in-code-as-depth-cards-compared-to-reference-paintings expected_artifact names 'mp4'
