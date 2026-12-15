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

Manim Community: renders one Scene class of a Python script to out/<scene>.<format>. Quality l 480p15, m 720p30, h 1080p60 (default), p 1440p60, k 2160p60. LaTeX (Tex, MathTex) is installed. png is for a still scene; render animations as video and sample them with video.frames. trace: true also writes out/trace.json, the object log (render.trace.v1) of every frame Manim draws: each text (Text, MarkupText, Tex, MathTex) and each other mobject (groups opened) with its box in pixels, class, colour, opacity and text; it takes one output slot. measure.trace scores it against a golden script's log, and measure.layout reads it for text cut off, overlap and contrast. This image's default video is H.264 (x264) with AAC in MP4. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for Manim maths and explainer animation. Not for After Effects exports: use lottie.render.

## Choice

- Best for: Manim maths and explainer animation
- Not for: After Effects exports
- Instead: `lottie.render`
- Costs: cpu on cpu, start 45.0 s, 7 s per output_second (estimate)
- Limits: wall 1800 s
- Evidence (best_for, row): ops.py OPS['manim.render'] guidance
- Evidence (costs, estimate): design estimate for quality h (1080p60) on 16 vCPU
- Evidence (limits, row): ops.py OPS['manim.render'] params and guidance
- Evidence (instead, row): ops.py OPS['lottie.render'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [manim](../tool/manim.md) (`tool:manim`): ops.py row manim.render: its guidance names Manim
- uses [texlive](../tool/texlive.md) (`tool:texlive`): ops.py row manim.render: its guidance names LaTeX

## Linked from

- [Generate a teaching Manim animation with collision check and frame review](../method/generate-a-teaching-manim-animation-with-collision-check-and-frame-review.md) (`method:generate-a-teaching-manim-animation-with-collision-check-and-frame-review`) uses this
- [Specialist chain for Manim films: brief, mathematics, storyboard, scene](../method/specialist-chain-brief-math-storyboard-scene-for-manim-films.md) (`method:specialist-chain-brief-math-storyboard-scene-for-manim-films`) uses this
- [Write a verbose LaTeX scene spec before Manim code](../method/write-a-verbose-latex-scene-spec-before-manim-code.md) (`method:write-a-verbose-latex-scene-spec-before-manim-code`) uses this
- [manim-slides](../repo/jeertmans--manim-slides.md) (`repo:jeertmans/manim-slides`) uses this
- [manim-voiceover](../repo/manimcommunity--manim-voiceover.md) (`repo:manimcommunity/manim-voiceover`) uses this
- [render-box-course-lab-and-tutorial](../skill/render-box-course-lab-and-tutorial.md) (`skill:render-box-course-lab-and-tutorial`) uses this
- [render-box-data-and-documentary-story](../skill/render-box-data-and-documentary-story.md) (`skill:render-box-data-and-documentary-story`) uses this
- [render-box-engineering-report-with-plots](../skill/render-box-engineering-report-with-plots.md) (`skill:render-box-engineering-report-with-plots`) uses this
- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-explainer-film-of-a-simulation](../skill/render-box-explainer-film-of-a-simulation.md) (`skill:render-box-explainer-film-of-a-simulation`) uses this
- [render-box-glsl](../skill/render-box-glsl.md) (`skill:render-box-glsl`) uses this
- [render-box-manim](../skill/render-box-manim.md) (`skill:render-box-manim`) uses this
- [render-box-physics-experiment-explainer](../skill/render-box-physics-experiment-explainer.md) (`skill:render-box-physics-experiment-explainer`) uses this
- [render-box-solver-or-simulator-written-from-scratch](../skill/render-box-solver-or-simulator-written-from-scratch.md) (`skill:render-box-solver-or-simulator-written-from-scratch`) uses this
- [render-box-vision-measure](../skill/render-box-vision-measure.md) (`skill:render-box-vision-measure`) uses this
- [render-pipeline-data-infographic](../skill/render-pipeline-data-infographic.md) (`skill:render-pipeline-data-infographic`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [Flat vector](../style/flat-vector.md) (`style:flat-vector`) uses this
- [Motion graphics](../style/motion-graphics.md) (`style:motion-graphics`) uses this
- [Plotter and geometric line art](../style/plotter-and-geometric-line-art.md) (`style:plotter-and-geometric-line-art`) uses this
- [Geometric construction](../style/plotter-and-geometric-line-art--geometric-construction.md) (`style:plotter-and-geometric-line-art/geometric-construction`) uses this
- [Waves, optics and fields](../system/waves-optics-and-fields.md) (`system:waves-optics-and-fields`) uses this
- [Manim graphical unit frame tests](../verifier/manim-graphical-unit-frame-tests.md) (`verifier:manim-graphical-unit-frame-tests`) verifies this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Manim Axes reference](https://docs.manim.community/en/stable/reference/manim.mobject.graphing.coordinate_systems.Axes.html) · Reviewed 2026-12-12 · For manim.render, record axis ranges and lengths, then independently convert the analytic curve from plot coordinates into scene and frame coordinates.
  **Limit** · The visible marker center also depends on camera framing and animation easing. Avoid using the renderer’s own coordinate conversion as the sole reference.
- [Manim Community render configuration](https://docs.manim.community/en/stable/guides/configuration.html) · Reviewed 2026-12-12 · manim.render passes scene selection, quality, format, optional fps and transparency to the Manim CLI. The wrapper rejects transparent MP4 output.
  **Limit** · The trace parameter is a Render Box extension. The CLI documentation alone cannot establish trace completeness.
