# Bind a navigation bake to the collision surface and agent

Method · `method:bind-a-navigation-bake-to-the-collision-surface-and-agent`

A saved navigation mesh can still load after a terrain edit. Keep the bake with the geometry and build settings that produced it.

- Source: docs/methods-simulation-physics.md#bind-a-navigation-bake-to-the-collision-surface-and-agent
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-simulation-physics.md#bind-a-navigation-bake-to-the-collision-surface-and-agent)

## Decide

Identify the collision triangles or walkable spans, world transform and mask used by the baker. Check that a visible floor or overhang is present in those inputs before treating it as a navigation constraint. Save the builder version, agent radius and height, climb and slope bounds, and grid settings with the output. Track picture and review-note changes outside the bake inputs when they do not affect those values.

## Expected artifact

Reuse a bake when its inputs are unchanged and a reopened query agrees. A changed mask or mesh can invalidate the bake while the source height raster stays byte-identical. An actor setting used by the baker changes the bake identity. Retain the old bake for its own revision and read back the replacement before using it in a shot or simulation.

## Check

Bake two terrain banks connected by a bridge. Change a caption, then narrow the bridge by changing only the walkable geometry. Reopen the earlier bake in both versions. Read the authored collision inputs first. Rebuild the geometry change and query both bakes using the same actor and endpoints. Measure: Compare the current collision geometry, transform, walkability mask and agent build settings with the inputs that produced the opened navigation mesh. Verify which floor or overhang triangles actually entered the build. Sample the same endpoint pair on the matching bake. Control: Compare a presentation-only edit and a collision edit at the same coordinates. Keep the route query settings and selected actor fixed while comparing the bake inputs. Inputs: Bind the collision mesh or span hashes, world transform, walkability mask, agent and grid settings, builder version, saved navigation mesh and the query endpoints. | Outcome | Pattern | Next step | | --- | --- | --- | | `bake-inputs-match` | The geometry, transform and builder settings still match the opened bake and a control query reopens with the same result. | Reuse the bake and check the current actor’s clearance if a passage remains blocked. | | `bake-inputs-changed` | The opened file belongs to older collision or agent settings, even though the surface looks similar or the height raster matches. | Bake the requested collision inputs and agent settings, reopen the replacement and repeat the held query before staging travel. |

## Provenance

[Pinned Recast generator](https://github.com/isaac-mason/recast-navigation-js/blob/8a2ece9f8b4947fcb328e17c7ac76c41744021b3/packages/recast-navigation-generators/src/generators/generate-solo-nav-mesh.ts#L280-L325) · [JavaScript terms](https://github.com/isaac-mason/recast-navigation-js/blob/8a2ece9f8b4947fcb328e17c7ac76c41744021b3/LICENSE) (MIT) · [Recast terms](https://github.com/isaac-mason/recastnavigation/blob/599fd0f023181c0a484df2a18cf1d75a3553852e/License.txt) (zlib).
