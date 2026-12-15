# Route a visual explanation by intent to SVG, chart, Mermaid, HTML or Manim

Method · `method:route-a-visual-explanation-by-intent-to-svg-chart-mermaid-html-or-manim`

Pick the cheapest renderer that serves the user verb (static SVG/Chart.js/Mermaid first, interactive HTML for stateful demos, Manim only for asked-for animation), then write one self-contained block under a hard complexity budget.

- Source: https://github.com/hkuds/deeptutor/blob/2f3eada2f7e756d8ff1efa0045722357b6ecd3a6/deeptutor/agents/visualize/prompts/en/analysis_agent.yaml
- First published 2025-12-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/HKUDS/DeepTutor)
- Also called: figure complexity budget, svg vs mermaid vs chartjs, teaching figure generation, visual genre, visualization routing

## When to use

A chat answer or document block needs a figure, chart, diagram, interactive demo or animation.

## Decide

Route on the verb not the topic: how-it-works to illustrative SVG/HTML, parts to structural SVG/Mermaid, steps to flowchart, data to Chart.js, UI to HTML mockup; never Manim just because the topic is math.

## Inputs

User request, conversation history, optional source context.

## Method

Analysis agent returns render_type, visual_genre and a brief as JSON; generator emits exactly one fenced block (svg/javascript/mermaid/html) with no prose; obey limits: subtitle <= 5 words, 2-3 meaning-bearing colours, <= 4 boxes per row, 6+ components become an overview, sentence case, text >= 11 px, one root svg with xmlns and viewBox and theme classes.

## Expected artifact

One renderable SVG, Chart.js config JSON, Mermaid source, HTML page, or a Manim job.

## Check

The block parses under the strict validator and renders; the figure respects the complexity limits.

## Failure clue

Several <svg> roots, title-case labels, decorative colours, a flowchart chosen for a how-it-works question.

## Provenance

HKUDS/DeepTutor@2f3eada2 deeptutor/agents/visualize/prompts/en/{analysis_agent,code_generator_agent}.yaml

## Links

- alternative to [Route a diagram request to clean SVG or editable Excalidraw](route-a-diagram-request-to-clean-svg-or-editable-excalidraw.md) (`method:route-a-diagram-request-to-clean-svg-or-editable-excalidraw`): adds a verb-to-genre table, Chart.js and Manim routes and numeric complexity limits
- part of [DeepTutor](../repo/hkuds--deeptutor.md) (`repo:hkuds/deeptutor`): method:route-a-visual-explanation-by-intent-to-svg-chart-mermaid-html-or-manim provenance names 'hkuds deeptutor'
- uses [HTML](../format/html.md) (`format:html`): method:route-a-visual-explanation-by-intent-to-svg-chart-mermaid-html-or-manim summary names 'html'
- uses [JSON](../format/json.md) (`format:json`): method:route-a-visual-explanation-by-intent-to-svg-chart-mermaid-html-or-manim method names 'json'
- uses [Mermaid](../format/mermaid.md) (`format:mermaid`): method:route-a-visual-explanation-by-intent-to-svg-chart-mermaid-html-or-manim summary names 'mermaid'
- uses [SVG](../format/svg.md) (`format:svg`): method:route-a-visual-explanation-by-intent-to-svg-chart-mermaid-html-or-manim summary names 'svg'
- uses [manim](../tool/manim.md) (`tool:manim`): method:route-a-visual-explanation-by-intent-to-svg-chart-mermaid-html-or-manim summary names 'manim'

## Linked from

- [Plan a sourced book as a concept graph then typed block pages](plan-a-sourced-book-as-a-concept-graph-then-typed-block-pages.md) (`method:plan-a-sourced-book-as-a-concept-graph-then-typed-block-pages`) uses this
- [Strict parse of generated visualization code before render](../verifier/strict-parse-of-generated-visualization-code-before-render.md) (`verifier:strict-parse-of-generated-visualization-code-before-render`) verifies this
