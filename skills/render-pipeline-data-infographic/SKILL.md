---
name: render-pipeline-data-infographic
description: The whole production pipeline of a data and infographic desk, in order - data and sources, the story and chart list, design, charts and maps built from the data in code, the fact check, animation and delivery - each stage a round on one world with its operations, settings, the measured check that ends it and what the world then holds. Load it first for a chart, an infographic sheet, a data story, an animated chart or a map graphic where every number must trace to a source; it names the skill that does each stage's build.
---

# Data and infographic desk: the pipeline

A data graphic is a claim. The data and its sources are the truth; every mark, label and sentence answers to them.
Charts are drawn from the data in code, never by a picture model, so a check can read every value back. Work as rounds
on one world (`render-box-worlds`): each stage writes source only, renders once, ends on its measured check and is
kept or branched. The stage ids are pipeline-build's for the kind `data-infographic`.

Build skills: a still chart, diagram or infographic sheet is `render-box-infographic-and-diagram`; an animated chart,
map route or data chapter is `render-box-data-and-documentary-story`; a field or volume on a colour scale is
`render-box-scientific-dataset-visualization`; a route over a map is `render-box-route-and-journey-map`. Styles: Flat
vector, Motion graphics and Kinetic typography are usual; what a style changes per stage is read from
`docs/styles/<style-slug>.md`, section Production, before design.

## Stage order

| # | Stage | Makes | Build skill | Check that ends it |
|---|---|---|---|---|
| 1 | data | clean data, source notes | this folder, `data.md` | every figure traces to a source |
| 2 | story | the finding, the chart list | `render-studio-script` (method) | the editor approves the angle |
| 3 | design | chart types, palette, layout frame | `render-box-infographic-and-diagram` | palette and type pass on one frame |
| 4 | charts | charts and maps from the data | `render-box-infographic-and-diagram` | drawn values equal the data |
| 5 | factcheck | checked graphics, check record | this folder, `factcheck.md` | every number and label signed |
| 6 | deliver | stills and films per platform | `render-box-data-and-documentary-story` | files decode; text legible at size |

## 1. Data and sources (`data`)
For: numbers someone can trace. Takes: datasets, documents, the question. Makes: a clean table with units and dates, a
source note per column (who published it, when, how it was collected), and the cleaning script. Ops: `sandbox.run`
for reading and cleaning (your own Python over the inputs). Check: every value traces to a named source; units and
dates on every column; the cleaning script reruns to the same table. Detail: `data.md`. Hosted: code first.
Ask: how do I record where each number came from? Sources: SOURCES.md, stage 1.

## 2. Story (`story`)
For: one finding, said plainly. Takes: the clean data. Makes: a title that states the finding, the chart list (one
chart a point), the order. Settings: a top three or five, not ten; two slices for a share. Check: each chart's title is
a sentence a reader can check against the chart; the editor's yes. Hosted: mixed: a model may draft titles; every
number in them is read from the table. Ask: how do I write a chart title that states the finding? Sources: stage 2.

## 3. Design (`design`)
For: one visual system for every chart. Takes: the chart list. Makes: chart types, a palette, type sizes, one style
frame as SVG. Ops: `svg.render` for the frame; `measure.layout` with minimum size and contrast. Settings: grey for
context and one strong colour for the focus; the same variable keeps the same colour; no more than about seven
category colours; vary lightness so colour-blind readers can tell values apart; a tested palette for classes;
position or length for the values that matter most. Check: the frame passes `measure.layout`; the palette tells its
classes apart in greyscale. Hosted: code first. Ask: which palette suits five categories? Sources: stage 3.

## 4. Charts and maps (`charts`)
For: every chart and map drawn from the data. Takes: data, design. Makes: SVG charts, maps and diagrams from code.
Ops: `svg.render`; `graphviz.render` or `mermaid.render` for diagrams written as text; `measure.chart_truth` on bar
charts; `measure.layout` on every SVG. Settings: label directly instead of a legend; no spare text; a colour bar with
units on any colour scale. Check: `measure.chart_truth` passes on every bar chart; no label overlap; every other chart
type has its values read back by script against the table. Hosted: code first: the data must be true.
Ask: how do I check that drawn bars match my data? Sources: stage 4.

## 5. Fact check (`factcheck`)
For: a second reader before anything leaves the desk. Takes: charts, the story, the data and source notes. Makes: a
check record: every number, label and claim, its source row, pass or fix. Ops: `measure.chart_truth` again on the
final SVGs; `sandbox.run` to pull every number from the final SVG text and match it to the table. Check: every row of
the record passed; the fact checker signs. Detail: `factcheck.md`. Hosted: code first.

## 6. Animation and delivery (`deliver`)
For: the right file for each place. Takes: checked graphics. Makes: PNG and PDF stills, an animated film where asked.
Ops: `svg.render` to PNG or PDF; `manim.render` or `web.capture` for animation; `lottie.render` for Lottie files;
`media.verify` on every film. Settings: reveal the whole, then the parts; animate between time points so change is
followed; interpolated frames are never shown as measured values. Check: files decode; text legible at the platform's
size (`measure.layout`); the film's last frame equals the checked still. Point: `render-box-data-and-documentary-story`
for timing and narration. Ask: how do I animate a bar chart between years? Sources: stage 6.

## Order of rounds when unsure

Table and sources, then one chart in grey, then the focus colour, then direct labels, then the title as the finding,
then the other charts, then the fact check, then motion.

## Where to read more

Still charts and label checks: `render-box-infographic-and-diagram`. Charts on video and narration:
`render-box-data-and-documentary-story`. Colour maps and scales: `render-box-scientific-dataset-visualization`.
SOURCES.md marks each stage that has no practitioner source yet.
