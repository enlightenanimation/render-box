# Erode a noise heightmap with simulated droplets

Method · `method:erode-a-noise-heightmap-with-simulated-droplets`

Make procedural terrain believable by simulating many water droplets that pick up and deposit sediment over a noise heightmap.

- Source: https://github.com/aidan-clyens/TerrainGenerator/blob/02799328a7b321d4ca5b22f603dfdabd12db2eeb/MgeeGames/ProceduralTerrainGenerator/Scripts/HydraulicErosion.cs
- Status: proposed
- First published 2020-10-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/aidan-clyens/TerrainGenerator)
- Also called: hydraulic erosion, terrain
- 'terrain' also names, in rank order: `skill:render-box-environment-and-diorama`

## When to use

Noise-only terrain looks artificial for a landscape shot.

## Decide

Apply droplet hydraulic erosion after noise and before texturing and scatter.

## Inputs

Heightmap array; droplet count, inertia, erosion and deposition rates.

## Method

Spawn droplets at random cells; follow the gradient with inertia; erode when capacity exceeds load, deposit otherwise; evaporate; repeat; then derive masks for rivers and slopes.

## Expected artifact

Eroded heightmap and flow mask.

## Check

Channel network visible; total sediment conserved within tolerance; rendered relief shows gullies.

## Failure clue

Pits and spikes: deposition radius too small or step too large.

## Provenance

repo:aidan-clyens/terraingenerator; repo:jaysmito101/terraforge3d

## Links

- part of [TerrainGenerator](../repo/aidan-clyens--terraingenerator.md) (`repo:aidan-clyens/terraingenerator`): graph-locators.json: definition read in aidan-clyens/TerrainGenerator at 02799328a7b321d4ca5b22f603dfdabd12db2eeb, MgeeGames/ProceduralTerrainGenerator/Scripts/HydraulicErosion.cs
- uses [render-box-procedural](../skill/render-box-procedural.md) (`skill:render-box-procedural`): skill:render-box-procedural summary names 'terrain'
