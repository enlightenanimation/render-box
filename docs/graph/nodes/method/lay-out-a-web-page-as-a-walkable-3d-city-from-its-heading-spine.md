# Lay out a web page as a walkable 3D city from its heading spine

Method · `method:lay-out-a-web-page-as-a-walkable-3d-city-from-its-heading-spine`

Read a page heading spine with per-section weights, then map sections to buildings, links to doors and images to billboards to make a walkable world and GLB.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/packages/portal/plugins/three-ws-portal/skills/walk-a-website/SKILL.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: heading outline, page structure, website to 3d

## When to use

Someone wants the structure of a page cheaply, a page comparison, or a 3D version of a site.

## Decide

Use the spine for analysis; build the world only when a 3D output is wanted.

## Inputs

A public URL.

## Method

Fetch the outline; weight sections; lay out districts by weight; place doors per link marked internal or external; place billboards; export GLB and colliders.

## Expected artifact

A district layout and GLB of the page.

## Check

Every section maps to one district; door targets resolve.

## Failure clue

Pages without headings collapse into one district.

## Provenance

https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/packages/portal/plugins/three-ws-portal/skills/walk-a-website/SKILL.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:lay-out-a-web-page-as-a-walkable-3d-city-from-its-heading-spine provenance names 'nirholas three ws'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:lay-out-a-web-page-as-a-walkable-3d-city-from-its-heading-spine summary names 'glb'
