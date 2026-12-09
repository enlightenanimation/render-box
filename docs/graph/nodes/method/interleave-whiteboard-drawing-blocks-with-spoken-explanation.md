# Interleave whiteboard drawing blocks with spoken explanation

Method · `method:interleave-whiteboard-drawing-blocks-with-spoken-explanation`

Answer a question with a short spoken answer first, then draw one meaningful board block at a time and explain it before drawing the next, with the fewest simple elements.

- Source: https://github.com/thu-maic/openmaic
- Also called: board drawing, explain with diagram, whiteboard agent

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

- part of [OpenMAIC](../repo/thu-maic--openmaic.md) (`repo:thu-maic/openmaic`)
- uses [SVG](../format/svg.md) (`format:svg`)

## Linked from

- [Whiteboard layout and shape geometry eval](../verifier/whiteboard-layout-and-shape-geometry-eval.md) (`verifier:whiteboard-layout-and-shape-geometry-eval`) verifies this
