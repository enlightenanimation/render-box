# Lock palette and add water depth before judging a code-built 3D game

Method · `method:lock-palette-and-add-water-depth-before-judging-a-code-built-3d-game`

Raise a code-only Three.js game from default AI look with four ordered art passes, proven by a synced split-screen comparison.

- Source: https://x.com/i/article/2128081180201197569
- First published: unknown (the page declares no machine-readable publication date)
- Also called: Beer-Lambert water, code game art pass, palette lock

## When to use

An agent-written Three.js scene or game looks like default AI output (neon UI, flat materials, plain water).

## Decide

Apply palette lock, procedural detail, water depth and contact shading in that order before asking for new content.

## Inputs

The scene source; a three-to-four colour palette; one icon atlas; the water mesh and a depth estimate.

## Method

Pin HUD and materials to the palette and cut icons from one atlas; carve procedural textures and layered architecture in code; shade water with Beer-Lambert absorption by depth plus shadowing under bridges; add contact shadows.

## Expected artifact

The same scene with a coherent palette, depth-tinted water and grounded objects.

## Check

Render the default and revised versions with identical camera and object paths as a wipe; count palette-off pixels and compare shallow vs deep water hue.

## Failure clue

Neon accents surviving in UI, uniform water colour regardless of depth, floating objects without contact darkening.

## Provenance

saved reference; https://x.com/i/article/2128081180201197569

## Links

- part of [Four art rules for AI code games](../project/four-art-rules-for-ai-code-games.md) (`project:four-art-rules-for-ai-code-games`): project:four-art-rules-for-ai-code-games summary names 'beer lambert water'
- uses [three](../tool/three.md) (`tool:three`): method:lock-palette-and-add-water-depth-before-judging-a-code-built-3d-game summary names 'three'
