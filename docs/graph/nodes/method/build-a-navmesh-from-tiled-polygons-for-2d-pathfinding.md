# Build a navmesh from Tiled polygons for 2D pathfinding

Method · `method:build-a-navmesh-from-tiled-polygons-for-2d-pathfinding`

Draw walkable areas as convex polygons on a Tiled object layer (or derive them from tiles), load them as a navigation mesh and find paths by A* over polygons instead of grid cells.

- Source: https://github.com/mikewesthad/navmesh/blob/b264bc3c145b59fdc0b64ac76833abb391423019/README.md
- First published 2017-06-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/mikewesthad/navmesh)
- Also called: navmesh, polygon pathfinding, tiled navmesh
- 'navmesh' also names, in rank order: `repo:mikewesthad/navmesh`

## When to use

Agents in a 2D game or simulation need fast paths through a tile or polygon level.

## Decide

Use a polygon navmesh when the map is large or open; grids when it is small and dense.

## Inputs

Tiled map with a navmesh object layer of convex polygons; or tile collision data.

## Method

1. Author or generate convex walkable polygons. 2. Build the mesh (shared edges become portals). 3. A* across polygons, then smooth through portals (funnel). 4. Optionally shrink polygons by the agent radius.

## Expected artifact

Path as a list of points for a follower sprite.

## Check

Debug-draw the mesh and the path; check the path never crosses walls.

## Failure clue

Non-convex or unconnected polygons produce no path; agents clip corners without radius padding.

## Provenance

mikewesthad/navmesh README.md and tiled-navmesh-guide.md

## Links

- part of [navmesh](../repo/mikewesthad--navmesh.md) (`repo:mikewesthad/navmesh`): method:build-a-navmesh-from-tiled-polygons-for-2d-pathfinding decision names 'navmesh'
- uses [phaser](../tool/phaser.md) (`tool:phaser`): read in mikewesthad/navmesh at b264bc3c145b: README.md names 'phaser'
- uses [Tiled map editor](../tool/tiled.md) (`tool:tiled`): method:build-a-navmesh-from-tiled-polygons-for-2d-pathfinding summary names 'tiled'
