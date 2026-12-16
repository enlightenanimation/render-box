# Interleave whiteboard drawing blocks with spoken explanation

Method · `method:interleave-whiteboard-drawing-blocks-with-spoken-explanation`

Answer a question with a short spoken answer first, then draw one meaningful board block at a time and explain it before drawing the next, with the fewest simple elements.

- Source: https://github.com/thu-maic/openmaic/blob/1e614b3d203abe1058fa049a56866b15d201429c/CHANGELOG.md
- First published 2026-03-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/THU-MAIC/OpenMAIC)
- Also called: board drawing, explain with diagram, whiteboard agent
- 'whiteboard agent' also names, in rank order: `method:give-a-canvas-agent-a-typed-shape-schema-and-tool-only-actions`

## When to use

An agent explains on a shared whiteboard while speaking.

## Decide

Use the board only when a drawing helps; prefer simple geometry and labels; keep reference frames, units and conditions in each claim.

## Inputs

Question, whiteboard tools taking SVG path plus viewBox, current board state.

## Method

Speak a substantive answer; read the board; draw a block with shapes in local path coordinates scaled by the viewBox, placing rotated shapes by their centre; explain it; read again before the next mutation using the board's sequence number.

## Expected artifact

A board whose blocks match the spoken steps.

## Check

Layout and shape-geometry evals: no overlaps or off-board elements, proportions preserved.

## Failure clue

Planning the whole diagram silently first; absolute coordinates inside a shape path; stale sequence numbers.

## Provenance

thu-maic/openmaic skills/classroom/classroom-explanation, skills/pbl/pbl-explanation, eval/whiteboard-shapes/README.md

## Links

- part of [OpenMAIC](../repo/thu-maic--openmaic.md) (`repo:thu-maic/openmaic`): method:interleave-whiteboard-drawing-blocks-with-spoken-explanation provenance names 'thu maic openmaic'
- uses [SVG](../format/svg.md) (`format:svg`): method:interleave-whiteboard-drawing-blocks-with-spoken-explanation inputs names 'svg'

## Linked from

- [Whiteboard layout and shape geometry eval](../verifier/whiteboard-layout-and-shape-geometry-eval.md) (`verifier:whiteboard-layout-and-shape-geometry-eval`) verifies this
