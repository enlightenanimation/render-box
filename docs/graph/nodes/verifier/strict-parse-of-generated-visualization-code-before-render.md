# Strict parse of generated visualization code before render

Verifier · `verifier:strict-parse-of-generated-visualization-code-before-render`

Deterministic local check of model-written figure code (single well-formed SVG with xmlns and camelCase viewBox, strict JSON Chart.js with type and data, Mermaid starting with a diagram keyword); a failure goes to a repair agent with the exact error and a smallest-change mandate.

- Source: https://github.com/hkuds/deeptutor/blob/2f3eada2f7e756d8ff1efa0045722357b6ecd3a6/deeptutor/agents/visualize/prompts/en/review_agent.yaml
- Also called: chartjs json validation, mermaid syntax check, repair with exact error, svg validation

## Links

- part of [DeepTutor](../repo/hkuds--deeptutor.md) (`repo:hkuds/deeptutor`): read in hkuds/deeptutor at 2f3eada2f7e7: deeptutor/agents/visualize/prompts/en/review_agent.yaml
- verifies [Mermaid](../format/mermaid.md) (`format:mermaid`): verifier:strict-parse-of-generated-visualization-code-before-render summary names 'mermaid'
- verifies [SVG](../format/svg.md) (`format:svg`): verifier:strict-parse-of-generated-visualization-code-before-render summary names 'svg'
- verifies [Route a visual explanation by intent to SVG, chart, Mermaid, HTML or Manim](../method/route-a-visual-explanation-by-intent-to-svg-chart-mermaid-html-or-manim.md) (`method:route-a-visual-explanation-by-intent-to-svg-chart-mermaid-html-or-manim`): read in hkuds/deeptutor at 2f3eada2f7e7: deeptutor/agents/visualize/prompts/en/review_agent.yaml
