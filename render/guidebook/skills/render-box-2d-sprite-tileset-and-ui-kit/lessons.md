# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Write the kit spec (cell, palette, baseline, light direction) before the first asset. Otherwise: each asset drawn with its own palette, light and scale. Source: https://www.derekyu.com/makegames/pixelart.html
- Test every tile on a 3 by 3 repeat and keep trimming off for tiles. Otherwise: tiles that show seams when repeated. Source: https://github.com/odrick/free-tex-packer-core
- Pad 1 px and extrude 1 px in the atlas. Otherwise: texture bleeding between packed frames. Source: https://github.com/odrick/free-tex-packer-core
- Pack at 1x and let the engine scale. Otherwise: enlarging sprites in the sheet. Source: https://www.youtube.com/watch?v=7T6yOk5n-zk
- Relaxed pose, one layer per bending part, overlap at joints, no detail across pivots. Otherwise: rig-unfriendly character art. Source: https://www.youtube.com/watch?v=CQKQk0qw5W8
- Ask the engine first and deliver the image and its data file together. Otherwise: shipping an atlas without data, or data for the wrong engine. Source: https://github.com/odrick/free-tex-packer-core

## Common failures and their fixes

- Mixed pixel sizes or a drifting palette across files. Fix: one `spec.json`, checks on every output.
- Anchor drift: the character slides or jitters when looped. Fix: fixed canvas and anchor; check the planted foot.
- Bleeding at atlas edges in the engine. Fix: extrude 1 px and pad 1 px; no trimming for tiles.
- Loops that pop. Fix: design the last pose to lead into the first; compare them.
- Tiles that only work in the sample arrangement. Fix: test with a random map covering every neighbour combination.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From phaserjs/phaser, skills/tilemaps/SKILL.md (MIT).**
- The interchange a tileset must survive is a Tiled JSON map beside the sheet image: the map names the tileset, tile size, margin and spacing, and layers of tile indices. Orientation (orthogonal, isometric, staggered, hexagonal) comes from the JSON.
- Tile positions are in tiles; pixel positions are relative to the layer. Empty cells are index -1 or null.
- Flips and rotations arrive as flags, so a tileset must not rely on pre-flipped duplicates.
- Collision is declared per tile index or by tile property: carry a property such as `collides` on solid tiles.
- Object layers carry spawn points and regions; a tile object's frame is its gid minus the tileset's firstgid.
- Agent loop: **judge**. The proof of a tileset is loading it and drawing a test map in `interactive.play` (or a `web.snapshot` of one), not looking at the sheet. Phaser's GPU layer, tint and physics details do not carry over.

**From gamedev-skills/awesome-gamedev-agent-skills, skills/godot/godot-tilemap/SKILL.md (Apache-2.0).**
- A second engine reads the same deliverable as one tile set shared by several layers (ground, walls, decoration); navigation and collision are per layer and off on decorative ones.
- Terrain rules place tiles from code (connect a set of cells, or a path); that is what a 47-tile blob set exists for, so a set meant for it must contain every edge and corner case.
- Agent loop: **judge**. Fill a random region with the blob set in a page and look for holes; a missing tile fails. Godot itself is not on our routes.
