# Make pixel effects and sprites as JSON recipes baked to a palette

Method · `method:make-pixel-effects-and-sprites-as-json-recipes-baked-to-a-palette`

Describe pixel art as JSON recipes (palette, sprite grids, poses, motion templates, simulated effects like fire, smoke and water) that a dependency-free toolkit validates, simulates and bakes into palette pixels, then exports as PNG, sprite sheet or GIF.

- Source: https://github.com/skulitom/Pixelbolt/blob/e66e33d4559d271990649ed874abb12ea9c3e476/skills/pixelbolt-pixel-art/SKILL.md
- First published 2026-09-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/skulitom/Pixelbolt)
- Also called: palette bake, pixel effect recipe, pixelbolt, sprite sheet json
- 'pixelbolt' also names, in rank order: `repo:skulitom/pixelbolt`

## When to use

An agent must make game-ready pixel sprites, tiles, icons or looping effects.

## Decide

Recipes over painting pixels by hand; simulate effects then quantise to the palette; edit a stored revision instead of redrawing.

## Inputs

Size, palette, brief, engine target.

## Method

Write or adapt a recipe; validate against the schema; render and inspect a contact sheet with diagnostics; fix faults; export atlas or GIF; for edits, patch the stored revision.

## Expected artifact

PNG, sprite sheet with atlas, or GIF plus the recipe.

## Check

Inspector diagnostics clean; frames loop; size and palette as asked.

## Failure clue

Free-drawn pixels drift off palette or break the loop.

## Provenance

https://github.com/skulitom/Pixelbolt/blob/e66e33d4559d271990649ed874abb12ea9c3e476/skills/pixelbolt-pixel-art/SKILL.md; https://github.com/skulitom/Pixelbolt/blob/e66e33d4559d271990649ed874abb12ea9c3e476/AGENTS.md; https://github.com/skulitom/Pixelbolt/blob/e66e33d4559d271990649ed874abb12ea9c3e476/docs/

## Links

- alternative to [Author pixel sprites as text grids compiled to an atlas](author-pixel-sprites-as-text-grids-compiled-to-an-atlas.md) (`method:author-pixel-sprites-as-text-grids-compiled-to-an-atlas`): both compile text sources to sprites; this adds simulated effects and poses
- part of [Pixelbolt](../repo/skulitom--pixelbolt.md) (`repo:skulitom/pixelbolt`): method:make-pixel-effects-and-sprites-as-json-recipes-baked-to-a-palette provenance names 'skulitom pixelbolt'
- uses [PNG](../format/png.md) (`format:png`): method:make-pixel-effects-and-sprites-as-json-recipes-baked-to-a-palette summary names 'png'
