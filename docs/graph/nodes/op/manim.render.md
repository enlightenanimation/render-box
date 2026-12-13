# manim.render

Render Box operation · `op:manim.render`

Manim Community: renders one Scene class of a Python script to out/<scene>.<format>. Quality l 480p15, m 720p30, h 1080p60 (default), p 1440p60, k 2160p60.

- Source: ops.py (OPS['manim.render'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: animate equations, manim.render, math explainer, 数学动画

## Guidance

Manim Community: renders one Scene class of a Python script to out/<scene>.<format>. Quality l 480p15, m 720p30, h 1080p60 (default), p 1440p60, k 2160p60. LaTeX (Tex, MathTex) is installed. png is for a still scene; render animations as video and sample them with video.frames. trace: true also writes out/trace.json, the object log (render.trace.v1) of every frame Manim draws: each text (Text, MarkupText, Tex, MathTex) and each other mobject (groups opened) with its box in pixels, class, colour, opacity and text; it takes one output slot. measure.trace scores it against a golden script's log, and measure.layout reads it for text cut off, overlap and contrast. This image's default video is H.264 (x264) with AAC in MP4. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them.

## Links

- uses [manim](../tool/manim.md) (`tool:manim`): ops.py row manim.render: its guidance names Manim
- uses [texlive](../tool/texlive.md) (`tool:texlive`): ops.py row manim.render: its guidance names LaTeX

## Linked from

- [Generate a teaching Manim animation with collision check and frame review](../method/generate-a-teaching-manim-animation-with-collision-check-and-frame-review.md) (`method:generate-a-teaching-manim-animation-with-collision-check-and-frame-review`) uses this
- [Specialist chain for Manim films: brief, mathematics, storyboard, scene](../method/specialist-chain-brief-math-storyboard-scene-for-manim-films.md) (`method:specialist-chain-brief-math-storyboard-scene-for-manim-films`) uses this
- [Write a verbose LaTeX scene spec before Manim code](../method/write-a-verbose-latex-scene-spec-before-manim-code.md) (`method:write-a-verbose-latex-scene-spec-before-manim-code`) uses this
- [render-box-manim](../skill/render-box-manim.md) (`skill:render-box-manim`) uses this
- [render-box-vision-measure](../skill/render-box-vision-measure.md) (`skill:render-box-vision-measure`) uses this
- [Manim graphical unit frame tests](../verifier/manim-graphical-unit-frame-tests.md) (`verifier:manim-graphical-unit-frame-tests`) verifies this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Manim Axes reference](https://docs.manim.community/en/stable/reference/manim.mobject.graphing.coordinate_systems.Axes.html) · Reviewed 2026-12-12 · For manim.render, record axis ranges and lengths, then independently convert the analytic curve from plot coordinates into scene and frame coordinates.
  **Limit** · The visible marker center also depends on camera framing and animation easing. Avoid using the renderer’s own coordinate conversion as the sole reference.
- [Manim Community render configuration](https://docs.manim.community/en/stable/guides/configuration.html) · Reviewed 2026-12-12 · manim.render passes scene selection, quality, format, optional fps and transparency to the Manim CLI. The wrapper rejects transparent MP4 output.
  **Limit** · The trace parameter is a Render Box extension. The CLI documentation alone cannot establish trace completeness.
