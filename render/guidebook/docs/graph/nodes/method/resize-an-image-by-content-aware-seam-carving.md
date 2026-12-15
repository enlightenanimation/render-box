# Resize an image by content-aware seam carving

Method · `method:resize-an-image-by-content-aware-seam-carving`

Shrink or enlarge an image along one axis by repeatedly removing or duplicating the lowest-energy connected pixel seam, so important content keeps its proportions.

- Source: https://github.com/esimov/caire/blob/03d85de0f44000e5ad9bfc8f6a1695117d91c5a5/README.md
- First published 2018-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/esimov/caire)
- Also called: caire, content-aware resize, liquid rescale, seam carving
- 'caire' also names, in rank order: `repo:esimov/caire`

## When to use

An image must change aspect ratio without cropping out or squashing subjects.

## Decide

Use seam carving when backgrounds have low-detail areas; protect faces or masked regions; fall back to crop when energy is uniform.

## Inputs

Image, target width/height, optional protection mask or face detection.

## Method

Compute an edge-energy map; find the minimal-cost 8-connected vertical (or horizontal) seam by dynamic programming; remove it (or insert an averaged copy when enlarging); add high energy on protected regions; repeat until the target size.

## Expected artifact

Resized image of the target size.

## Check

Faces and marked objects keep their aspect; no visible tears along removed seams.

## Failure clue

Straight lines bend or faces distort when protection is off or the size change is large relative to low-energy area.

## Provenance

esimov/caire README @ pinned commit

## Links

- part of [caire](../repo/esimov--caire.md) (`repo:esimov/caire`): method:resize-an-image-by-content-aware-seam-carving provenance names 'esimov caire'
- uses [PNG](../format/png.md) (`format:png`): read in esimov/caire at 03d85de0f440: README.md names 'png'
