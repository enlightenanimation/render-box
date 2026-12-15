# Project an engineering drawing from the 3D part

Method · `method:project-an-engineering-drawing-from-the-3d-part`

Write a script that projects dimensioned orthographic views, hole callouts and a title block from the part's geometry into a PDF, so the drawing follows every model change.

- Source: https://github.com/earthtojake/text-to-cad/blob/f288a308c42cac6fcc26f9a41a4338e6e85a653b/skills/engineering-drawing/SKILL.md
- Licence: MIT
- First published 2026-04-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/earthtojake/text-to-cad)
- Also called: dimensioned drawing, shop drawing

## When to use

Someone needs a shop drawing or dimensioned sheet of a CAD part.

## Decide

Drawings are derived documents, not hand-drawn; cut layouts are toolpaths, not drawings.

## Inputs

build123d part and its named facts (holes, sizes)

## Method

Import the part and its facts beside the model, place views and dimensions between geometry points, add centre marks and notes on an ISO sheet, rerun after any model change.

## Expected artifact

PDF drawing

## Check

Read what the run prints and the PDF; dimensions match the model facts.

## Failure clue

Dimensions typed by hand drifting from the model.

## Provenance

https://github.com/earthtojake/text-to-cad@f288a308c42c skills/engineering-drawing/SKILL.md

## Links

- part of [text-to-cad](../repo/earthtojake--text-to-cad.md) (`repo:earthtojake/text-to-cad`): method:project-an-engineering-drawing-from-the-3d-part provenance names 'earthtojake text to cad'
- requires [MIT](../licence/mit.md) (`licence:mit`): licence field: MIT
- requires [build123d](../tool/build123d.md) (`tool:build123d`): method:project-an-engineering-drawing-from-the-3d-part inputs names 'build123d'
- uses [PDF](../format/pdf.md) (`format:pdf`): method:project-an-engineering-drawing-from-the-3d-part summary names 'pdf'
