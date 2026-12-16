# Data and infographic desk pipeline

A newsroom graphics desk: data and sources, story, design, charts and maps, fact check, animation and delivery.

Ask for it by: data story, animated charts, infographic production, newsroom graphics. Lead skill: `skills/render-box-infographic-and-diagram/SKILL.md`. Run the stages in order; a stage starts only when the gate before it passed, and a failed gate sends the work back to the stage that made it (`docs/loop.md`).

Customers ask for it as: infographic; data graphic; data visualisation; data visualization; chart; charts; animated chart; statistics; dashboard graphic; data story; infografía; infographie; datenvisualisierung; 信息图; 数据可视化; インフォグラフィック; 인포그래픽; инфографика; data viz; bar chart; pie chart; line chart; survey results; annual report; kpi; numbers right; accurate numbers; sales figures; the numbers; per district; by region.

Words and deliverables that point to it: data, numbers, chart, charts, graph, statistics, stats, infographic, plot, dataviz, figures, percentages, visualise, visualize, survey, results, metrics, kpi, values, accurate, investor.

When a brief could also be another kind, ask: Is it built from real numbers that must stay accurate?

Kind skill, every stage in full: `skills/render-pipeline-data-infographic/SKILL.md`.

Project types that follow it: `infographic-and-diagram` (whole), `map-story-and-terrain-flythrough` (whole), `route-and-journey-map` (whole), `scientific-dataset-visualization` (whole).

Hosted maker decision for `infographic-and-diagram`: code first. Best for the code route: data, labels and type must be true. Not for a generator.

## Stages

| # | Stage | Purpose | Skill | Operations (open route) | Hosted option | Gate | Hand-off |
|---|---|---|---|---|---|---|---|
| 1 | Data and sources (`data`) | Get, clean and document the data. | `skills/render-pipeline-data-infographic/data.md` | `sandbox.run` | code route | every figure traces to a source | data to story |
| 2 | Story (`story`) | Find the finding and write the story and chart list. | `skills/render-studio-script/SKILL.md` | `sandbox.run` | code route | editor approves the angle; every figure the story claims is recomputed by the analysis script (sandbox.run) | chart list to design |
| 3 | Design (`design`) | Design the chart types, style and layout. | `skills/render-box-infographic-and-diagram/SKILL.md` | `svg.render` | code route | design approved | design to build |
| 4 | Charts and maps (`charts`) | Build the charts and maps from the data in code. | `skills/render-box-infographic-and-diagram/SKILL.md` | `svg.render`, `manim.render`, `measure.chart_truth` | code route | measure.chart_truth: every mark matches the data | charts to fact check |
| 5 | Fact check (`factcheck`) | Check every number, label and claim against the data. | `skills/render-pipeline-data-infographic/factcheck.md` | `measure.chart_truth`, `sandbox.run` | code route | fact check signed | graphics to animation and delivery |
| 6 | Animation and delivery (`deliver`) | Animate and export for each platform. | `skills/render-studio-grade-deliver/SKILL.md` | `lottie.render`, `media.transcode`, `media.verify` | code route | media.verify passes | files to publication |

## Each round: what it needs, what it adds, and the world at its end

1. **Data and sources.** Needs from the stage before: the request. In: datasets, sources. Out: clean data, source notes. Owner: data reporter. Check that ends it: every figure traces to a source. World at end: clean data, source notes, added to the world.
2. **Story.** Needs from the stage before: data to story. In: data. Out: story, chart list. Owner: reporter, editor. Check that ends it: editor approves the angle; every figure the story claims is recomputed by the analysis script (sandbox.run). World at end: story, chart list, added to the world beside the outputs of stage 1.
3. **Design.** Needs from the stage before: chart list to design. In: chart list. Out: style frames. Owner: graphics designer. Check that ends it: design approved. World at end: style frames, added to the world beside the outputs of stages 1 to 2.
4. **Charts and maps.** Needs from the stage before: design to build. In: data, design. Out: charts, maps. Owner: graphics developer. Check that ends it: measure.chart_truth: every mark matches the data. World at end: charts, maps, added to the world beside the outputs of stages 1 to 3.
5. **Fact check.** Needs from the stage before: charts to fact check. In: charts, story. Out: checked graphics. Owner: fact checker. Check that ends it: fact check signed. World at end: checked graphics, added to the world beside the outputs of stages 1 to 4.
6. **Animation and delivery.** Needs from the stage before: graphics to animation and delivery. In: checked graphics. Out: videos, images. Owner: motion designer. Check that ends it: media.verify passes. World at end: videos, images, added to the world beside the outputs of stages 1 to 5.

## Studio practice, from published sources

- **Request and triage.** purpose: Take requests from the newsroom and decide what to make and what to decline.
- **Audience and format choice.** purpose: Discuss the users and their needs before deciding what to build.
- **Data exploration.** purpose: Chart the data early to find themes, outliers, errors and gaps in reporting.
- **Design iterations.** purpose: Refine sketches until the reader’s question is answered clearly. gate: If a story does not benefit from a graphic, none is made.
- **Accuracy review.** purpose: Check that the chart represents the data and does not mislead by scale or context.
- **Desk standards.** purpose: Hold graphics to the site design standard before publication.
- **Templates and publication.** purpose: Publish, using prepared templates for recurring topics so charts go out fast. handoff: The embed goes to the news team.

Sources:

- How we work (NPR Visuals team, 2014): https://blog.apps.npr.org/2014/06/04/how-we-work.html
- DatosRTVE workflow talk (transcript) (Datawrapper blog, RTVE data unit, 2024): https://www.datawrapper.de/blog/rtve-paula-guisado-jaime-gutierrez
- Striking the balance between graphic design and data journalism (Online Journalism Blog (Reuters Graphics interview), 2020): https://onlinejournalismblog.com/2020/12/16/striking-the-balance-between-graphic-design-and-data-journalism-design-is-a-conversation/
- Visualisation as an editorial process (Online Journalism Blog (book chapter extract), 2026): https://onlinejournalismblog.com/2026/01/07/visualisation-as-an-editorial-process/
- Visualization as the Workhorse of Data Journalism (DataJournalism.com (Data Journalism Handbook), ): https://datajournalism.com/read/handbook/one/delivering-data/visualization-as-the-workhorse-of-data-journalism
- Newsroom Datawrapper guide, next steps (Reuters Graphics, ): https://reuters-graphics.github.io/newsroom-datawrapper-guide/next-steps
