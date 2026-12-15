# Measure a cast shadow on an editable receiver layer

Method · `method:measure-a-cast-shadow-on-an-editable-receiver-layer`

A shadow should travel with its caster while the plate underneath remains reusable.

- Source: docs/methods-lighting-shading.md#measure-a-cast-shadow-on-an-editable-receiver-layer
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-lighting-shading.md#measure-a-cast-shadow-on-an-editable-receiver-layer)

## Decide

Keep the shadow receiver, caster and backing plate separate. Measure the shadow contribution by comparing receiver samples with and without the caster at fixed lighting.

## Expected artifact

The darkened region moves only in the shadow result. Read probes before and after the change and verify untouched regions and the input plate retain their original values.

## Check

Place an inert toy block above a flat receiver. Move the caster sideways while keeping the receiver plate and exposure fixed. Compare a reusable receiver layer with a baked dark patch in the plate.

## Provenance

[LuxCoreRender/LuxCore at pinned source](https://github.com/LuxCoreRender/LuxCore/blob/4af33377a9c5fa7fefee8304dcda6193e511a1e8/include/slg/film/film.h) · [Terms](https://github.com/LuxCoreRender/LuxCore/blob/4af33377a9c5fa7fefee8304dcda6193e511a1e8/COPYING.txt) (Apache-2.0 for the cited core file).
