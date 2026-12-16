---
name: render-box-3d-game-ready-model-and-prop
description: Build or optimise a 3D asset a game engine can load - real scale, clean pivot, a triangle budget, UVs, baked base colour, normal and packed occlusion-roughness-metallic maps, levels of detail, collision, GLB export and a presentation sheet. Use it for "a low-poly sword I can drop into my game", "turn this sculpt into a game asset with baked textures", "a crate, a barrel and a lamp as GLB with collision", "optimise this model to 5,000 triangles", "export this vehicle with the right scale and pivot". Not for characters that must move, presentation renders only, whole scenes, flat sprites or engineering parts with tolerances.
---

# 3D game-ready model and prop

Use it when the deliverable is the asset file. Send characters that must move to `render-box-rigged-character-and-motion-cycle`, presentation renders to `render-box-character-showcase-and-turnaround`, whole scenes to `render-box-environment-and-diorama`, and flat sprites and tiles to `render-box-2d-sprite-tileset-and-ui-kit`. Read `render-box-3d-assets` for the mesh tools.

## What done looks like

- The asset as GLB (FBX or OBJ when asked): real scale in metres, pivot at the base centre or the grip, +Y up in glTF, transforms applied, one to three materials, clean names.
- Textures: base colour, normal, and one packed occlusion-roughness-metallic map, at 512 to 2048 px, power-of-two sizes.
- A stated budget met: triangles, materials, texture size, and levels of detail when asked (each about half the triangles of the one before).
- Optional collision mesh (convex pieces) and a facts file: dimensions, triangles, vertices, UV sets, texel density.
- A presentation sheet: lit view, wireframe view, UV layout and a size reference.
- Checks passed: the exported GLB re-imports in Blender with the same object, material and triangle counts; triangles and quads only; no non-manifold edges unless intended; UVs inside 0 to 1 with no overlap for baked maps; texel density within 20 percent across parts; normals outward; the shape matches its source (`measure.mesh_match`).

## Define the look first

- **The object** and its real size in metres.
- **Budget:** triangles (prop 500 to 5,000; hero prop 5,000 to 20,000; vehicle 20,000 to 60,000), texture size, materials.
- **Style:** photoreal means baked detail and full material maps; low poly means flat colours from a palette texture and no normal map; hand-painted means light painted into the base colour and roughness near 1.
- **Source:** build from a description in code, optimise a supplied high-poly model, or rebuild from a reference image.
- **Target engine and format;** whether collision and levels of detail are needed.
- **Moving parts:** doors, wheels and lids as separate objects with pivots at their hinges.
- **From the person:** references, the budget, the engine.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Low poly, voxel and PS1 retro: goal: Ten props sharing one palette texture · look: flat shading; under 800 triangles each; one 64 px palette; nearest filtering; pivot at base · fixed: what the person supplied (product, logo, footage, words, data) · checks: triangles per prop under 800; one material across the set; re-import of the GLB keeps object, material and triangle counts; then seen: it reads at phone size and nothing looks unfinished · judge at: frame 1 from the front and from three-quarters · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-3d-game-ready-model-and-prop`; the style file, here `docs/styles/low-poly-voxel-and-ps1-retro.md`; `render-box-3d-code-eval` (for `measure.mesh_match`); `render-box-blender` (for `blender.preview`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with 3d game-ready model and prop"}`; `docs_list {q: "what number passes for 3d game-ready model and prop"}`; `docs_list {q: "what should I do first on 3d game-ready model and prop"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/build_prop.py` · `src/budget.json`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `blender.preview {script: "src/build_prop.py", frame_start: 1, frame_end: 1, samples: 8}` as saved in the recipe; it writes one still of the set. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At frame 1 from the front and from three-quarters: `measure.mesh_match` of the re-imported GLB against the built mesh, min_iou 0.98; from the script: under 800 triangles a prop, one material. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 block-out at real scale, check: real size within 2 percent of the brief · 2 final mesh within budget, check: under 800 triangles a prop · 3 unwrap (lookup), check: no overlapping islands; texel density even within 10 percent · 4 textures or bake (lookup), check: one material across the set; palette as briefed · 5 export, re-import, preview (lookup), check: re-import keeps object, material and triangle counts. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: topology, unwrap, baked maps and budgets. Not for a generator: a generated concept image may be the reference.

## Steps

1. **Block out.** `build.py` builds the object in Blender from primitives, modifiers and, for repeated detail, Geometry Nodes, at real scale. For hard mechanical shapes `cad.build` makes exact solids to import. Render four views with `blender.preview` and tile them with `image.sheet`. Check proportion against the reference; change dimensions in the script, never by hand.
2. **High detail** (baked styles only). Bevels (2 segments, limited by bevel weight, placed before subdivision), panel lines and sculpt-like detail by modifiers: Bevel, Displace with procedural textures, Boolean cuts. This is the bake source.
3. **Low-poly mesh.** Model it directly in the script (preferred for props), or reduce the high one: Decimate (`decimate_type='COLLAPSE'`, `ratio`) for hard shapes, `bpy.ops.object.quadriflow_remesh(target_faces=...)` for organic ones, then a Weighted Normal modifier (weight 100, keep sharp) and sharp edges where the angle exceeds 30 to 45 degrees. `blender.check` for counts; `measure.mesh_match` against the high mesh. If the silhouette changed, spend more triangles on silhouette edges and fewer on flat faces.
4. **Unwrap.** Seams at hard edges and hidden sides; Smart UV Project (island margin 0.01 to 0.02, angle limit 66 degrees) for hard surfaces, a seam-based unwrap for organic ones; pack the islands; one UV set. Shift mirrored islands one U unit so occlusion is not baked twice. Render the UV layout to an image and check stretch and texel density.
5. **Materials.** Procedural materials by script, or `material.synth` for tileable wood, metal and stone.
6. **Bake** in Cycles by script with `bpy.ops.object.bake`: selected-to-active from high to low for the normal map (cage extrusion 1 to 3 percent of the size, a 32-bit float non-colour image), then base colour, roughness, metallic and ambient occlusion; margin 8 to 16 px; 1 sample for data maps. Pack occlusion, roughness and metallic into the red, green and blue of one image with a short numpy and Pillow script in `sandbox.run` (`image.convert` only converts and resizes one image). Check the normal map for skewed gradients and seams; add support edges or split normals where baking skews.
7. **Game material.** One Principled BSDF fed by the baked images. Render lit and unlit previews and compare with the high version using `measure.visual {expect: "match"}`.
8. **Levels of detail and collision** (when asked). Decimate copies at ratios 0.5 and 0.25; `mesh.collision {mesh, max_hulls}` builds the convex pieces.
9. **Export and validate.** Apply transforms, set the pivot, export GLB (`export_format`, `export_apply`, `export_yup`); re-import it in the same script and compare counts; `model.preview` on the exported file confirms it looks the same outside Blender.
10. **Present.** A 6-second turntable and the sheet (lit, wireframe, UV, facts); `render-box-character-showcase-and-turnaround` has the turntable steps.

`Mesh.use_auto_smooth` no longer exists in Blender 5.3: use `bpy.ops.object.shade_auto_smooth` or the Smooth by Angle modifier.

A worked source-only world for the smallest version is in `examples/common/grid/3d-game-ready-model-and-prop/` (written from reading, not run).

## Add complexity in this order

1. Correct silhouette and scale as a flat-coloured low-poly mesh.
2. Clean topology inside the budget, correct normals.
3. UVs with even texel density.
4. Base colour only (flat or palette).
5. Roughness and metallic.
6. Baked normal and occlusion from a high version.
7. Wear and story detail: edge wear by curvature, dirt by occlusion, decals.
8. Moving parts with pivots; levels of detail; collision.
9. Variants from the same script (sizes, colours, damage states) as a batch.

## Sub-kinds

- **Low-poly stylised prop:** steps 1, 3, 4 and 9; colours from one small palette texture; no bake.
- **Photoreal baked prop:** all steps; 2048 px maps.
- **Hand-painted prop:** bake occlusion and a top-down gradient into the base colour, then paint-like variation by noise; roughness high.
- **Vehicle or weapon:** separate moving parts; pivots at hinges and wheel centres; named empties as sockets for muzzle, grip and seats.
- **Modular kit:** pieces snap on a grid (1, 2 or 4 m); pivots on a corner; a shared trim-sheet texture.
- **Scan or generated-mesh clean-up:** start at step 3 with a remesh, then unwrap and bake from the scan.
- **Kit of small props:** one script, many seeds, one atlas texture.
- **Retro console look:** 300 to 1,500 triangles, 64 to 256 px textures with nearest filtering, vertex colours for light.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Photoreal 3D (`photoreal-3d`) | core | Baked detail from a high version into 2048 px maps; judged on normal-map seams, texel density and silhouette. | no bake operation with checks; retopology is decimate or remesh only |
| Stylized 3D (`stylized-3d`) | core | Chunky bevels and gradient colour; bake the gradient and occlusion into base colour so it survives export. | no bake operation with checks |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | core | The simplest route: direct modelling in code, 300 to 1,500 triangles, one tiny palette texture with nearest filtering. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | core | Kit pieces on a grid with shared pivots; often also rendered to isometric sprites from the same models. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | core | Light lives in the texture: bake occlusion and a top-down gradient into base colour, roughness near 1. | no texture paint operation; paint is procedural |
| Splat and scanned reality (`splat-and-scanned-reality`) | core | Scan to game asset: clean, retopologise, bake the scan's colour and detail onto the low mesh, remove baked-in light. | no retopology operation; baking from splats to textures is unverified |
| Toon and cel (`toon-and-cel`) | works | Deliver flat base colour, clean normals and an inverted-hull outline mesh as a second object; shading is the engine's job. | toon shading and outlines do not travel in glTF; the engine must redo them |
| Anime (`anime`) | works | Props for anime characters: flat colours, edited normals for clean shadow shapes, exported beside a VRM avatar. | no VRM export in the image; shadow maps are hand-made |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Folded-paper and clay props: visible thickness, slight unevenness, fibre or fingerprint normal detail baked. | no clay or paper material preset |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | Bottles, gems and potions: thickness and index of refraction exported through the glTF transmission extension. | transmission and volume extensions must be checked in the target engine |
| Pixel art (`pixel-art`) | works | Low-poly models with pixel textures and nearest filtering; texel size must be even across the model. | nothing |
| Shader and generative (`shader-and-generative`) | works | Procedural families: one script, many seeds, each export validated; the value is the variation system. | no batch quality gate across seeds |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | rare | Only as painted textures on simple props; the painted look is mostly a camera-side effect. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | rare | Props with drawn-line textures for sketchbook games; lines are painted into the texture, not rendered. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Hatching baked into the texture from occlusion and light direction. | nothing |
| Motion graphics (`motion-graphics`) | rare | Simple clean objects used inside motion pieces rather than games. | nothing |
| Kinetic typography (`kinetic-typography`) | rare | Extruded 3D lettering as a game logo or sign object. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | Abstract forms exported for real-time use; little demand as game assets. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | Dither is usually a screen effect in the engine; only the texture can carry it in the asset. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | Old monitors, consoles and chrome objects as props; the look itself is post-processing. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | rare | Props restricted to a few tones; a texturing choice rather than a route. | nothing |
| Footage with VFX (`footage-with-vfx`) | rare | A prop built to sit in a filmed plate; real scale and light-neutral textures matter. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | rare | Props of the era, not the graphics. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | core | The classic hard-surface deliverable. | normal-map bake from high to low model is hand-written |

No fit: 2D cut-out and rigged puppet, Flat vector, Plotter and geometric line art, Analog film and archive.

## Sound

None.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Shape against the source | `measure.mesh_match {candidate, reference}` | inside its chamfer and overlap limits |
| Counts after export | re-import in the script | objects, materials and triangles equal |
| Texel density | script | within 20 percent across parts |
| Baked look | `measure.visual` against the high version | `expect: "match"` (it reads at most 640 px a side) |
| Collision | `mesh.collision` | coverage and excess inside tolerance |
| Level of detail | Decimate ratio | each about half the one before |

## Bones from a baked animation (Dem Bones)

When a prop's motion exists only as baked vertex frames (a cloth or simulation cache, a shape-key take), turn it into
bones and skin weights an engine plays: in a `sandbox.run` bash entry, `/opt/tools/sci/bin/python` has py-dem-bones
0.13.1 (BSD-3-Clause, Electronic Arts' Dem Bones). Export the rest mesh and every frame with the same vertex order,
call `solve_skinning(rest, poses, bone_count=n, faces=faces)`, and write the result's weights (bones x
vertices) and transforms (frames x bones x 4 x 4) into the glTF or the Blender rig. Check the refit: rebuild every frame from
the weights and transforms and keep the root-mean-square error under 1 per cent of the model's size; raise
`bone_count` when it is over. The solver may return fewer bones than asked; read the shape, never assume it.

## Not available yet

- A glTF validator, gltfpack and meshoptimizer: `sandbox.run` has no internet and they are not installed, so the re-import comparison is the check.
- Automatic all-quad retopology, one-call material baking packs, combined-atlas baking and vertex-animation textures: these are Blender extensions that are not in the worker image, and a script cannot install one.
- Tree, rock and building generators as extensions: write the generator in the script (`render-box-procedural`).
- A fixed-scale sprite render of the finished model as an operation.
