# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Shift mirrored islands by one U unit before baking. Otherwise: baking occlusion with mirrored UV islands stacked doubles the shadows.
- Split UV islands at every hard edge, add margin, bake with a cage. Otherwise: normal-map seams at hard edges.
- Bake to a 32-bit float, non-colour image and convert at the end. Otherwise: saving the normal map as an 8-bit sRGB image gives banding and wrong shading.
- Use shade_auto_smooth or a Weighted Normal modifier with keep_sharp. Otherwise: following older tutorials that set Mesh.use_auto_smooth; it no longer exists.
- Re-import the GLB in Blender and compare counts; preview with `model.preview`. Otherwise: assuming a validator or mesh compressor is in the sandbox; neither is, and it has no internet.
- Bake them to maps and feed only the inputs glTF carries. Otherwise: procedural materials vanish outside Blender.
- Triangulate before baking and export the same triangles. Otherwise: an engine and the baker triangulate quads differently, skewing the normal map.
- Pack channels with a numpy and Pillow script in `sandbox.run`. Otherwise: packing occlusion, roughness and metallic with `image.convert`, which only converts one image.

## Common failures and their fixes

- Wrong scale or pivot in the engine. Fix: build in metres, apply transforms, set the origin by script, and read dimensions back from the exported file.
- Faceted or dark shading patches. Fix: recalculate normals outward, mark sharp edges, add Weighted Normal; triangulate before export so the engine and the baker agree.
- Normal-map seams and skew. Fix: split UV islands at every hard edge, add margin, use a cage, bake at double size and downsample.
- Stretched or wasted UVs. Fix: more seams on curved parts; scale islands to equal texel density; pack to over 70 percent coverage.
- The asset looks different outside Blender. Fix: use only Principled inputs that glTF carries (base colour, metallic, roughness, normal, emission, occlusion); bake everything procedural; preview the exported GLB.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From the WASDEngine rigify SKILL.md (GPL-3.0, facts only) and shinyobjectz/raea blender-character-rigging (no licence, cited for order only).**
- Engine skeleton gate for a rigged delivery: exactly one deform root; root bone at the origin with no weights; no `WGT-`, ORG or MCH objects in the file; at most 4 influences (8 on desktop if the engine allows), weights normalized, weights under 0.01 removed; armature scale 1 and rotation 0; `.L` / `.R` names; bendy bones converted to real chains (extension `bbone_to_bones`). Check by re-importing the GLB, or by reading it with pypi pygltflib (MIT), and counting joints, roots, influences and morph names. Both sources stress-test raised arms and deep bends before export.
- Rebuild every frame from Dem Bones' weights and transforms and measure the error before export. Otherwise: a fit with too few bones ships a prop that swims.
