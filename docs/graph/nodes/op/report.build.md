# report.build

Render Box operation · `op:report.build`

Builds an engineering report PDF from measured numbers, figures and your prose, so no number is typed by hand.

- Source: ops.py (OPS['report.build'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: report.build, 生成分析报告文档

## Guidance

Builds an engineering report PDF from measured numbers, figures and your prose, so no number is typed by hand. doc is a JSON file: title, optional author, and sections, each with a heading, text in which every number is written {{name}}, optional figures (file names from figures, or objects with file and caption, whose caption may cite {{name}} too) and an optional table (a list of number names). numbers is a JSON object of named numbers: a plain value or an object with value, unit, interval [low, high], digits (significant figures, default 3) and source (the run or file it came from, shown in tables). figures lists the call's PNG, JPEG or SVG pictures. A {{name}} the numbers file lacks, or a figure the call does not name, refuses the call. Writes out/report.pdf (Typst, A4), out/report.typ (its source) and out/report.json: every number as shown with the sections that cite it, the numbers never cited, the figures used, and checks (every number from the file, each written form in the source, every figure cited). Make the numbers with physics.measure, measure.convergence or sandbox.run first. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for engineering report PDFs from measured numbers. Not for free-form documents: use typst.compile.

## Choice

- Best for: engineering report PDFs from measured numbers
- Not for: free-form documents
- Instead: `typst.compile`
- Costs: cpu on cpu, start 45.0 s, 2 s per call (estimate)
- Limits: A {{name}} the numbers file lacks, or a figure the call does not name, refuses the call; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 300 s
- Evidence (best_for, row): ops.py OPS['report.build'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one Typst compile of a few pages
- Evidence (limits, row): ops.py OPS['report.build'] params and guidance
- Evidence (instead, row): ops.py OPS['typst.compile'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row report.build: writes out/report.json
- uses [PDF](../format/pdf.md) (`format:pdf`): ops.py row report.build: writes out/report.pdf
- uses [typst](../tool/typst.md) (`tool:typst`): ops.py row report.build: its guidance names Typst

## Linked from

- [render-box-engineering-report-with-plots](../skill/render-box-engineering-report-with-plots.md) (`skill:render-box-engineering-report-with-plots`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Typst reference: the image function and figures](https://typst.app/docs/reference/visualize/image/) · Reviewed 2026-12-14 · report.build writes each figure as a Typst figure of an image and compiles the source with Typst's compile command.
  **Limit** · Typst lays the report out; report.build checks that every cited number comes from the numbers file and stands in the source, not that the prose interprets it correctly.
