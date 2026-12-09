# Strict parse of generated visualization code before render

Verifier · `verifier:strict-parse-of-generated-visualization-code-before-render`

Deterministic local check of model-written figure code (single well-formed SVG with xmlns and camelCase viewBox, strict JSON Chart.js with type and data, Mermaid starting with a diagram keyword); a failure goes to a repair agent with the exact error and a smallest-change mandate.

- Also called: chartjs json validation, mermaid syntax check, repair with exact error, svg validation

## Links

- part of [DeepTutor](../repo/hkuds--deeptutor.md) (`repo:hkuds/deeptutor`)
- verifies [Mermaid](../format/mermaid.md) (`format:mermaid`)
- verifies [SVG](../format/svg.md) (`format:svg`)
- verifies [Route a visual explanation by intent to SVG, chart, Mermaid, HTML or Manim](../method/route-a-visual-explanation-by-intent-to-svg-chart-mermaid-html-or-manim.md) (`method:route-a-visual-explanation-by-intent-to-svg-chart-mermaid-html-or-manim`)
