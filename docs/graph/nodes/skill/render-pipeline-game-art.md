# render-pipeline-game-art

Render Box skill · `skill:render-pipeline-game-art`

The whole production pipeline of 2D game art, in order - the art spec (pixel size, palette, grid, frame counts, engine format), concept and style guide, sprites tiles and UI, animation, packing for the engine, and the in-engine test - each stage a round on one world with its operations, settings, the measured check that ends it and what the world then holds. Load it first for a sprite set, a tileset with autotiles, a UI kit, or 3D models rendered to sprites; it names the skill that does each stage's build.

- Source: skills/render-pipeline-game-art/SKILL.md

## Links

- uses [font.bitmap](../op/font.bitmap.md) (`op:font.bitmap`): skills/render-pipeline-game-art/SKILL.md:65 names font.bitmap
- uses [image.palette_lock](../op/image.palette_lock.md) (`op:image.palette_lock`): skills/render-pipeline-game-art/SKILL.md:33 names image.palette_lock
- uses [image.pixel_clean](../op/image.pixel_clean.md) (`op:image.pixel_clean`): skills/render-pipeline-game-art/SKILL.md:40 names image.pixel_clean
- uses [image.sheet](../op/image.sheet.md) (`op:image.sheet`): skills/render-pipeline-game-art/SKILL.md:40 names image.sheet
- uses [interactive.play](../op/interactive.play.md) (`op:interactive.play`): skills/render-pipeline-game-art/SKILL.md:72 names interactive.play
- uses [kit.isometric](../op/kit.isometric.md) (`op:kit.isometric`): skills/render-pipeline-game-art/SKILL.md:49 names kit.isometric
- uses [measure.visual](../op/measure.visual.md) (`op:measure.visual`): skills/render-pipeline-game-art/SKILL.md:72 names measure.visual
- uses [model.sprite_sheet](../op/model.sprite_sheet.md) (`op:model.sprite_sheet`): skills/render-pipeline-game-art/SKILL.md:48 names model.sprite_sheet
- uses [sprite.flipbook](../op/sprite.flipbook.md) (`op:sprite.flipbook`): skills/render-pipeline-game-art/SKILL.md:56 names sprite.flipbook
- uses [sprite.pack](../op/sprite.pack.md) (`op:sprite.pack`): skills/render-pipeline-game-art/SKILL.md:64 names sprite.pack
- uses [sprite.slices](../op/sprite.slices.md) (`op:sprite.slices`): skills/render-pipeline-game-art/SKILL.md:49 names sprite.slices
- uses [sprite.tilemap](../op/sprite.tilemap.md) (`op:sprite.tilemap`): skills/render-pipeline-game-art/SKILL.md:64 names sprite.tilemap
- uses [godot](../tool/godot.md) (`tool:godot`): skills/render-pipeline-game-art/SKILL.md:72 names godot
