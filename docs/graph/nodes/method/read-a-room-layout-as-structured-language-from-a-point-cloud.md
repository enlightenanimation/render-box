# Read a room layout as structured language from a point cloud

Method · `method:read-a-room-layout-as-structured-language-from-a-point-cloud`

A model reads a scanned point cloud and outputs a sequence of layout commands (walls, doors, windows, boxes with parameters) that can be parsed, edited and drawn back as 3D shapes.

- Source: https://github.com/facebookresearch/scenescript/blob/main/inference.ipynb
- Also called: layout language from point cloud, room layout tokens, scenescript

## When to use

Turning a room scan into an editable structured layout.

## Decide

Use the structured command output as the scene representation rather than a mesh.

## Inputs

Point cloud of an indoor scene, model checkpoint.

## Method

Load the point cloud; run the model to decode a language sequence; parse it into entities with parameters; plot entities over the points to check.

## Expected artifact

A list of layout entities and a plot.

## Check

Plotted walls and openings sit on the scanned surfaces.

## Failure clue

Commands decoded with plausible but misplaced walls on sparse scans.

## Provenance

facebookresearch/scenescript inference.ipynb

## Links

- part of [scenescript](../repo/facebookresearch--scenescript.md) (`repo:facebookresearch/scenescript`)
- uses [PLY](../format/ply.md) (`format:ply`)
