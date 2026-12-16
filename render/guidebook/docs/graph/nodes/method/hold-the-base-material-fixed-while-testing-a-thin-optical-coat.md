# Hold the base material fixed while testing a thin optical coat

Method · `method:hold-the-base-material-fixed-while-testing-a-thin-optical-coat`

Check that an angle-dependent coating effect belongs to the coat rather than a painted texture.

- Source: docs/methods-lighting-shading.md#hold-the-base-material-fixed-while-testing-a-thin-optical-coat
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-lighting-shading.md#hold-the-base-material-fixed-while-testing-a-thin-optical-coat)

## Decide

Keep the base material and illumination unchanged while varying the optical coat parameters. Use one measurement sweep for each variant.

## Expected artifact

The authored base texture checksum remains equal. The reflected color can change with the coat and angle, unlike a fixed painted hue read as base color. Retain linear probes and the coating recipe.

## Check

Make a synthetic coated swatch with two named coat settings and compare two viewing angles. Paint a fixed highlight hue into the base texture for the wrong control.

## Failure clue

Paint a fixed highlight hue into the base texture for the wrong control.

## Provenance

[AcademySoftwareFoundation/OpenPBR at pinned source](https://github.com/AcademySoftwareFoundation/OpenPBR/blob/51b14a8afa42441881254d22a5fe807a95f35591/index.html) · [Terms](https://github.com/AcademySoftwareFoundation/OpenPBR/blob/51b14a8afa42441881254d22a5fe807a95f35591/LICENSE) (Apache-2.0).
