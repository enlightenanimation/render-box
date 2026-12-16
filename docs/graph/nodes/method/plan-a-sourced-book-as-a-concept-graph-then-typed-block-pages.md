# Plan a sourced book as a concept graph then typed block pages

Method · `method:plan-a-sourced-book-as-a-concept-graph-then-typed-block-pages`

From approved sources, draft a concept graph with prerequisite edges and a chapter spine in topological order, then plan each page as a mix of typed blocks (prose, callout, quiz, cards, figure, interactive, animation, timeline) that hand briefs to renderers.

- Source: https://github.com/hkuds/deeptutor/blob/2f3eada2f7e756d8ff1efa0045722357b6ecd3a6/deeptutor/book/prompts/en/page_planner.yaml
- First published 2025-12-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/HKUDS/DeepTutor)
- Also called: book generation, concept graph curriculum, interactive textbook, page planner blocks

## When to use

Turning a set of documents into a structured, illustrated learning book.

## Decide

Concepts and edges must be grounded in exploration evidence; chapters cover graph nodes in dependency order; pick blocks per page by what the content needs.

## Inputs

Book proposal, exploration report (summary, evidence chunks, candidate concepts).

## Method

Explore sources; draft concept_graph (nodes with weights, depends_on/extends/related edges with rationale) and chapters with covers lists; critique and finalise; per chapter, plan pages from the block catalogue with params; each visual block sends a one-line brief with chapter summary and objectives to the visualize or animation pipeline.

## Expected artifact

Concept graph JSON, chapter spine, per-page block plans and generated blocks.

## Check

Every chapter covers at least one node; chapter order respects depends_on; block params validate.

## Failure clue

Chapters out of dependency order, concepts with no evidence, pages that are all prose.

## Provenance

HKUDS/DeepTutor@2f3eada2 deeptutor/book/prompts/en/*.yaml

## Links

- part of [DeepTutor](../repo/hkuds--deeptutor.md) (`repo:hkuds/deeptutor`): method:plan-a-sourced-book-as-a-concept-graph-then-typed-block-pages provenance names 'hkuds deeptutor'
- uses [Generate a teaching Manim animation with collision check and frame review](generate-a-teaching-manim-animation-with-collision-check-and-frame-review.md) (`method:generate-a-teaching-manim-animation-with-collision-check-and-frame-review`): read in hkuds/deeptutor at 2f3eada2f7e7: deeptutor/book/prompts/en/animation.yaml
- uses [Route a visual explanation by intent to SVG, chart, Mermaid, HTML or Manim](route-a-visual-explanation-by-intent-to-svg-chart-mermaid-html-or-manim.md) (`method:route-a-visual-explanation-by-intent-to-svg-chart-mermaid-html-or-manim`): read in hkuds/deeptutor at 2f3eada2f7e7: deeptutor/book/prompts/en/animation.yaml
