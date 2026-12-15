# Brief template then builder prompt for an agent-built 3D scene

Method · `method:brief-then-builder-prompt-for-an-agent-built-3d-scene`

Two texts drive an agent building an engine scene: a data brief (title, logline, look anchored to a real reference, target screenshot, do-not-add list, space, zones, hero camera, practical lights, per-object parts files) and a builder prompt; review sheets after every stage.

- Source: https://github.com/shinyobjectz/raea/blob/3ad8c2cd855cd2017cc9e1b274c53d4c45e469d6/sdk/guides/craft/bevy/prompts.md
- First published 2026-10-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/shinyobjectz/raea)
- Also called: builder prompt, hero camera, notDoing list, practicals, review sheet, scene brief

## When to use

An agent must build an interior or exterior 3D scene that looks like a real place, not a generic game level.

## Decide

What the scene must hold physically is checked by the engine after each render; how it looks is set by the brief and target and judged while building.

## Inputs

Target in-engine screenshot, compare-only real photos, room dimensions, light fixtures with colour temperatures.

## Method

1) Fill the brief as data: look words plus the real thing it must resemble; target and compare-only references; an explicit not-doing list (unwanted weather, people, UI, brands). 2) Sections: space in metres, 3-6 zones, hero camera position/lens, every practical light. 3) One parts file per hero object. 4) Start the builder prompt from the brief: plan before code, route each object, place by measurement, coarse to fine, one shared wear recipe. 5) After every stage and fix, render fixed clay and colour review cameras and run the engine check for floating, sinking, interpenetrating, misplaced or under-detailed parts and boiling light.

## Expected artifact

brief.ts, NAME.parts.ts files, a scene, and review sheets per stage.

## Check

Engine check reports no placement or lighting faults; review sheet matches the target from the hero camera.

## Failure clue

Builder adds rain, neon or UI nobody asked for (missing not-doing list); scale drift because the room size was never stated.

## Provenance

shinyobjectz/raea sdk/guides/craft/bevy/prompts.md

## Links

- part of [raea](../repo/shinyobjectz--raea.md) (`repo:shinyobjectz/raea`): method:brief-then-builder-prompt-for-an-agent-built-3d-scene provenance names 'shinyobjectz raea'
- uses [Bevy](../tool/bevy.md) (`tool:bevy`): method:brief-then-builder-prompt-for-an-agent-built-3d-scene provenance names 'bevy'
