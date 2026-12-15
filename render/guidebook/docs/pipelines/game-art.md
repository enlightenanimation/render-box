# Game art production pipeline

Art for a game: spec (grid, palette, sizes), concepts, sprites and tiles, animation, packing for the engine, and in-engine test.

Ask for it by: pixel art game assets, sprite sheets and tilesets, game UI kit, 2D game art pipeline. Lead skill: `skills/render-box-2d-sprite-tileset-and-ui-kit/SKILL.md`. Run the stages in order; a stage starts only when the gate before it passed, and a failed gate sends the work back to the stage that made it (`docs/loop.md`).

Customers ask for it as: sprite sheet; spritesheet; tileset; tile set; game-ready; game ready; game asset; game assets; game ui; ui kit; concept art for; recursos de juego; assets de jeu; 游戏素材; 游戏美术; ゲーム素材; 게임 에셋; игровые ассеты; props for our game; texture atlas; game sprites; level tiles; hud icons; for our game; for my game; in our game; game props; game characters; character sprites; card art; card illustrations; game cards; icons for our game; mobile game.

Words and deliverables that point to it: sprite, sprites, tileset, tiles, asset, assets, icons, props, prop, uv, lod, tilemap, polycount, lowpoly, gamedev, platformer, rpg, cards, deck.

When a brief could also be another kind, ask: Are these assets that go into a game, rather than a film about it?

Kind skill, every stage in full: `skills/render-pipeline-game-art/SKILL.md`.

Project types that follow it: `2d-sprite-tileset-and-ui-kit` (whole), `interactive-piece` (whole), `playable-game-prototype` (stages test), `sticker-and-emoji-pack` (stages spec, concept, sprites).

Styles whose craft follows it: `dither-halftone-ascii-and-1-bit`, `pixel-art`. A style's own changes to each stage are on its page under Production.

Hosted maker decision for `2d-sprite-tileset-and-ui-kit`: mixed. Best for character and prop art made from the character sheet. Not for the grid, frame counts, tiles that must meet or exact palettes: use the code route (pack, palette lock).

## Stages

| # | Stage | Purpose | Skill | Operations (open route) | Hosted option | Gate | Hand-off |
|---|---|---|---|---|---|---|---|
| 1 | Art spec (`spec`) | Fix tile size, palette, resolution, frame counts and the engine's import format. | `skills/render-pipeline-game-art/spec.md` | `image.palette_lock` | code route | spec signed by the art director and engineer | spec to concept |
| 2 | Concept and style guide (`concept`) | Design the characters, tiles and UI against the spec. | `skills/render-studio-look-dev/SKILL.md` | `image.edit`, `image.pixel_clean` | image | concept approved | concepts to production |
| 3 | Sprites, tiles and UI (`sprites`) | Draw or render every sprite, tile and UI piece at the spec size. | `skills/render-box-2d-sprite-tileset-and-ui-kit/SKILL.md` | `image.pixel_clean`, `model.sprite_sheet`, `sprite.tilemap`, `sprite.slices` | code route | palette and grid checks pass (image.palette_lock) | sprites to animation |
| 4 | Animation (`animation`) | Animate the sprites to the frame counts. | `skills/render-box-2d-sprite-tileset-and-ui-kit/SKILL.md` | `sprite.flipbook`, `model.sprite_sheet` | code route | loops close; frame counts match the spec | frames to packing |
| 5 | Pack for the engine (`pack`) | Pack atlases and write the engine metadata. | `skills/render-box-2d-sprite-tileset-and-ui-kit/SKILL.md` | `sprite.pack`, `font.bitmap` | code route | atlas loads with the stated metadata | atlases to the engine |
| 6 | In-engine test (`test`) | Place the art in a test level and play it. | `skills/render-pipeline-game-art/test.md` | `interactive.play`, `measure.playtest` | code route | reads at game zoom; no seams in tiles | approved art to the game |

## Each round: what it needs, what it adds, and the world at its end

1. **Art spec.** Needs from the stage before: the request. In: game design. Out: art spec. Owner: art director. Check that ends it: spec signed by the art director and engineer. World at end: art spec, added to the world.
2. **Concept and style guide.** Needs from the stage before: spec to concept. In: spec. Out: concept sheet. Owner: concept artist. Check that ends it: concept approved. World at end: concept sheet, added to the world beside the outputs of stage 1.
3. **Sprites, tiles and UI.** Needs from the stage before: concepts to production. In: concepts, spec. Out: sprites, tiles, UI pieces. Owner: pixel artist. Check that ends it: palette and grid checks pass (image.palette_lock). World at end: sprites, tiles, UI pieces, added to the world beside the outputs of stages 1 to 2.
4. **Animation.** Needs from the stage before: sprites to animation. In: sprites. Out: animation frames. Owner: animator. Check that ends it: loops close; frame counts match the spec. World at end: animation frames, added to the world beside the outputs of stages 1 to 3.
5. **Pack for the engine.** Needs from the stage before: frames to packing. In: frames, tiles. Out: atlases, metadata. Owner: technical artist. Check that ends it: atlas loads with the stated metadata. World at end: atlases, metadata, added to the world beside the outputs of stages 1 to 4.
6. **In-engine test.** Needs from the stage before: atlases to the engine. In: atlases. Out: test build, notes. Owner: art director, designer. Check that ends it: reads at game zoom; no seams in tiles. World at end: test build, notes, added to the world beside the outputs of stages 1 to 5.

## Studio practice, from published sources

- **Layered source art.** purpose: Draw characters as separate layered pieces that can be combined.
- **Export frames and sheets.** purpose: Export frames as sprite sheets with data that describes them.
- **Rigged export from animation software.** purpose: Export rigged animation as sheets or engine files with anchors and baked effects.
- **Pack atlases.** purpose: Combine textures to cut draw calls.
- **Tile sets and maps.** purpose: Cut equal-size tiles and build maps from them.
- **Engine import and check.** purpose: Import into the engine and reimport when the source changes. handoff: Unity reimports changed animation files automatically.

Sources:

- Making a better 2D asset pipeline (Hamish Milne (developer, dev.to), 2021): https://dev.to/hamishmilne/making-a-better-2d-asset-pipeline-5d3e
- Editing 2D game assets (Kenney, 2026): https://kenney.nl/learn/editing-2d-game-assets
- Sprite sheets documentation (Aseprite (Igara Studio), ): https://www.aseprite.org/docs/sprite-sheet/
- Using TileSets (Godot Engine documentation, ): https://docs.godotengine.org/en/stable/tutorials/2d/using_tilesets.html
- Packing sprites into atlas textures (Unity documentation, ): https://docs.unity3d.com/Manual/sprite-atlas.html
- Harmony 22 Gaming Software Manual (Toon Boom, 2023): https://cdn3.toonboom.com/wp-content/uploads/2023/03/07094241/TB_Harmony22-gaming_manual_v4.pdf
