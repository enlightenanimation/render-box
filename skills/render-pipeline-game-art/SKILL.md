---
name: render-pipeline-game-art
description: The whole production pipeline of 2D game art, in order - the art spec (pixel size, palette, grid, frame counts, engine format), concept and style guide, sprites tiles and UI, animation, packing for the engine, and the in-engine test - each stage a round on one world with its operations, settings, the measured check that ends it and what the world then holds. Load it first for a sprite set, a tileset with autotiles, a UI kit, or 3D models rendered to sprites; it names the skill that does each stage's build.
---

# Game art: the pipeline

Game art is made to a spec an engine will read: one pixel size, one palette, one grid, fixed frame counts and a data
format. The spec is the truth, and every stage after it is checked against it by script. Work as rounds on one world
(`render-box-worlds`): each stage writes source only, renders once, ends on its measured check and is kept or
branched. The asset build lives in `render-box-2d-sprite-tileset-and-ui-kit`; this skill orders the stages, sets each
gate and says what passes. The stage ids are pipeline-build's for the kind `game-art`.

Neighbours: a 3D asset an engine loads is `render-box-3d-game-ready-model-and-prop`; an effect flipbook is
`render-box-game-vfx-and-particle-effect`; a store capsule or key art is `render-box-key-art-poster-and-cover-still`.
Styles: Pixel art, Low poly voxel and PS1 retro, Flat vector and Hand-painted 3D are the usual ones; what a chosen
style changes per stage is read from `docs/styles/<style-slug>.md`, section Production, before concept.

## Stage order

| # | Stage | Makes | Build skill | Check that ends it |
|---|---|---|---|---|
| 1 | spec | the art spec file | this folder, `spec.md` | engineer and art director agree; every number set |
| 2 | concept | style sheet, palette swatch | `render-studio-look-dev` (method) | concept approved at game zoom |
| 3 | sprites | sprites, tiles, UI pieces at spec size | `render-box-2d-sprite-tileset-and-ui-kit` | palette and grid hold in every file |
| 4 | animation | frames per clip | `render-box-2d-sprite-tileset-and-ui-kit` | loops close; frame counts equal the spec |
| 5 | pack | atlases, tile maps, fonts, data files | this skill, stage 5 below | atlas round trip equals the sources |
| 6 | test | test map played, notes | this folder, `test.md` | reads at game zoom; no seams |

## 1. Art spec (`spec`)
For: the numbers every later check reads. Takes: the game design (camera, zoom, engine, target screens). Makes: the
spec: pixel size (16, 32 or 48 px grid), palette, canvas per sprite with its anchor, frame counts and rates per clip,
tiling scheme, UI states, engine data format. Ops: `image.palette_lock` reads frames against the palette, so the
palette file is made here. Check: every number set; the tiling scheme named (16-tile four-neighbour or 47-tile
eight-neighbour). Detail: `spec.md`. Hosted: code first. Ask: which autotile scheme does my engine read?
Sources: SOURCES.md, stage 1.

## 2. Concept and style guide (`concept`)
For: a look the whole set keeps. Takes: the spec. Makes: a style sheet (one character, one tile cluster, one button)
and the palette swatch. Ops: `image.pixel_clean` to turn a drawn concept into clean pixels; `image.sheet` for a
contact sheet. Settings: a limited palette and a fixed canvas from the spec. Check: the sheet read at game zoom by the
art director; `image.palette_lock` passes on it. Hosted: generator first for concept drafts, then `image.pixel_clean`
and the palette check; a draft that fails twice goes to hand-written pixels. Ask: how do I turn a concept painting
into a 32 px sprite? Sources: stage 2.

## 3. Sprites, tiles and UI (`sprites`)
For: every sprite, tile and UI piece at spec size. Takes: concepts, spec. Makes: sprite frames, tiles, UI pieces with
nine-slice borders written down. Ops: `image.pixel_clean`; `model.sprite_sheet` to render a 3D model at fixed scale;
`kit.isometric` for modular isometric buildings; `sprite.slices` for sprite stacks from a voxel model. Settings: draw
only the parts that differ and generate the full tile set from them; think of each tile as four quarter tiles so
corners join. Check: one palette and one pixel size in every file; alpha 0 or 255 only; every bitmask case has a tile.
Hosted: mixed (as concept). Ask: how many tiles does a 47-tile autotile need drawn by hand? Sources: stage 3.

## 4. Animation (`animation`)
For: clips at the spec's frame counts. Takes: sprites. Makes: frames per clip on one canvas with a fixed anchor.
Ops: `sprite.flipbook` for equal-cell sheets; `model.sprite_sheet` for animated 3D sources; `image.palette_lock` on
every frame. Settings: leave 1 px clear inside each cell's edge, or the engine's filter smears colour into the next
cell. Check: `sprite.flipbook` passes its seam and cell-bleed checks; the anchor column constant through a clip;
frame counts equal the spec. Hosted: code first for the frames that ship. Ask: how do I keep a walk cycle's
feet planted in pixel art? Sources: stage 4.

## 5. Pack for the engine (`pack`)
For: files the engine loads without hand set-up. Takes: frames, tiles, UI pieces. Makes: packed atlases with their
data file, a tile map, bitmap fonts. Ops: `sprite.pack` (TexturePacker-style JSON), `sprite.tilemap` (Tiled JSON),
`font.bitmap` (BMFont). Settings: padding between cells so filtering does not bleed; texture filtering off at import;
grid snap equal to the tile size. Check: cut every frame back out by the data file and compare with its source,
equal; no colour at cell edges that is not the sprite's. Hosted: code first. Ask: what padding stops atlas bleeding?
Sources: stage 5.

## 6. In-engine test (`test`)
For: proof in play, not on a sheet. Takes: atlases, tile map. Makes: a test map that hits every neighbour case, played
headless; notes. Ops: `interactive.play` on a small web or Godot build; `measure.visual` on frames of the test map.
Check: no seam on the test map; every sprite reads at game zoom; the art director's yes. Detail: `test.md`.
Point: `render-box-playable-game-prototype` for the build. Ask: how do I paint a test map that covers every autotile
case? Sources: stage 6.

## Order of rounds when unsure

Spec and palette, then one character at one frame, then its idle and walk, then a tile cluster of the 16 base cases,
then the full set, then UI states, then packing, then the test map.

## Where to read more

Sprite, tile and UI steps and the numbers table: `render-box-2d-sprite-tileset-and-ui-kit`. Cut-out rigs for engines:
`render-box-rigged-character-and-motion-cycle`. SOURCES.md marks each stage that has no practitioner source yet.
