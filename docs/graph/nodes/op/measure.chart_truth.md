# measure.chart_truth

Render Box operation · `op:measure.chart_truth`

Checks that a bar chart's drawn lengths are proportional to its data.

- Source: ops.py (OPS['measure.chart_truth'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: measure.chart_truth, 图表比例核对

## Guidance

Checks that a bar chart's drawn lengths are proportional to its data. svg is the figure; data is a JSON list of numbers, a list of rows with a value, or an object with values, in the order the bars are drawn. The bars are the rectangles that stand on one baseline, as many as the data has values (mark_class narrows them to one class); upright and lying bars are both read. out/chart_truth.json gives, for each bar, its length, the value that length implies and the error as a share of the longest bar; proportional fails over tolerance (default 0.02), which catches a cut axis and a bar drawn by hand. values_in_text counts the data values written in the figure's text, and labels true makes a missing one a failure. Rectangles under a scale, rotate or matrix transform are not read and are counted; lines, areas and pies are not read: judge those by eye on web.snapshot. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for bar lengths proportional to data. Not for text layout: use measure.layout.

## Choice

- Best for: bar lengths proportional to data
- Not for: text layout
- Instead: `measure.layout`
- Costs: cpu on cpu, start 45.0 s, 1 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 300 s
- Evidence (best_for, row): ops.py OPS['measure.chart_truth'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one XML read and a comparison
- Evidence (limits, row): ops.py OPS['measure.chart_truth'] params and guidance
- Evidence (instead, row): ops.py OPS['measure.layout'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.chart_truth: writes out/chart_truth.json

## Linked from

- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-infographic-and-diagram](../skill/render-box-infographic-and-diagram.md) (`skill:render-box-infographic-and-diagram`) uses this
- [render-box-investor-pitch-film](../skill/render-box-investor-pitch-film.md) (`skill:render-box-investor-pitch-film`) uses this
- [render-pipeline-data-infographic](../skill/render-pipeline-data-infographic.md) (`skill:render-pipeline-data-infographic`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-studio-review](../skill/render-studio-review.md) (`skill:render-studio-review`) uses this
- [Art deco](../style/art-deco.md) (`style:art-deco`) uses this
- [Bauhaus geometric](../style/bauhaus-geometric.md) (`style:bauhaus-geometric`) uses this
- [Brutalist web](../style/brutalist-web.md) (`style:brutalist-web`) uses this
- [Constructivist poster](../style/constructivist-poster.md) (`style:constructivist-poster`) uses this
- [Constructivist chart](../style/constructivist-poster--constructivist-chart.md) (`style:constructivist-poster/constructivist-chart`) uses this
- [Memphis design](../style/memphis-design.md) (`style:memphis-design`) uses this
- [Mid-century modern](../style/mid-century-modern.md) (`style:mid-century-modern`) uses this
- [Op art optical](../style/op-art-optical.md) (`style:op-art-optical`) uses this
- [Swiss grid typography](../style/swiss-international-grid.md) (`style:swiss-international-grid`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [SVG 2: the rect element](https://www.w3.org/TR/SVG2/shapes.html#RectElement) · Reviewed 2026-12-13 · measure.chart_truth reads the bars as rect elements standing on one baseline and compares their lengths with the data.
  **Limit** · Only bar charts drawn as plain rectangles are read. Bars drawn as paths, transformed groups or a broken axis are not judged, and a proportional chart can still mislead by its choice of data.
