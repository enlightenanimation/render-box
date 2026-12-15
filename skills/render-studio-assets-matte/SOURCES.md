# Sources

All text in this skill is our own. Sources were read for method only; nothing was copied or re-hosted.

- kiln, https://github.com/uilianks/kiln, MIT: assets as code with named nested parts, a signed-volume test for outward faces, an agent-readable four-view preview with dimensions and triangle count.
- anymachine, https://github.com/apekshik/anymachine, MIT: model one part at a time beside a reference sheet; rebuild moving parts on measured joint axes as coaxial hinges; each joint a 0-1 property; verify by overlap checks and GLB re-import.
- AssetFurnace (image-to-3dlab), https://github.com/Bingeljell/image-to-3dlab, Apache-2.0 (its model weights carry other terms): a finish stage after generation (retopology, texture compression) before an asset is trusted.
- Polyfork, https://polyfork.dev, mixed (free meshes CC BY 4.0; source may not be redistributed): kit-level consistency of palette, scale and grid; nothing of it is used or re-hosted.
- Quaternius characters and Universal Animation Library, https://quaternius.com/packs/universalanimationlibrary.html, CC0: the safe base for humanoids and animation on one shared rig.
- MakeHuman licence pages, https://static.makehumancommunity.org/about/license.html, MPFB2 code GPL, core assets CC0: run the add-on outside the image and import only CC0 exports.
- Depth Anything V2 Small, https://huggingface.co/depth-anything/Depth-Anything-V2-Small, Apache-2.0 (Base, Large, Giant are CC-BY-NC-4.0 and excluded): relative depth for splitting a plate into layers.
- Apple ARKit blend-shape locations, https://developer.apple.com/documentation/arkit/arfaceanchor/blendshapelocation, vendor documentation: the shape names only, so curve sources map one to one.
- Rhubarb Lip Sync, https://github.com/DanielSWolf/rhubarb-lip-sync, MIT: its mouth-shape set tells which face shapes an asset must carry.
- glTF Transform, https://github.com/donmccurdy/glTF-Transform, MIT: `validate` on the exported GLB.
- Poly Haven, https://polyhaven.com, CC0, and ambientCG, https://ambientcg.com, CC0: HDRIs and materials when a plate needs real texture.
- Colour, light and matte follow-up report (this project's research folder, our own text): the tear-gap formula, layer counts, seam and stretch checks, sky drift.
- Characters and environments report and face-rig follow-up (this project's research folder, our own text): licence screening, Rigify default, small expressive non-human faces.
- This repository's licence rule: a file that imports `bpy` is GPL-3.0-or-later and never lives here (ours are in render-box-blender, and the export refuses one), which is why the shipped check scripts are numpy-only and the Blender scripts stay the agent's own.

## Lane and field notes

Every note is in our own words. A source with no stated licence gave facts only.

- **https://www.youtube.com/watch?v=ua8CrGf6wP8 (YouTube standard licence: cite, copy nothing)**: notes in `lane-matte-painting.md`.
- **calesthio/generative-media-skills vfx-compositing SKILL.md (MIT)**, https://github.com/calesthio/generative-media-skills: notes in `field-notes.md`.
- **blender/blender source, `rna_modifier.cc` and `rna_camera.cc` (GPL-2.0-or-later; names only, read 13 Dec 2026)**, https://github.com/blender/blender: notes in `field-notes.md`.
- **marcofugaro/three-projected-material README (MIT)**, https://github.com/marcofugaro/three-projected-material: notes in `field-notes.md`.
- **AustinZ21/cinematic-skills/skills/still-to-film/SKILL.md and its depth-shot template (MIT)**, https://github.com/AustinZ21/cinematic-skills: notes in `field-notes.md`.
- **Blender v5.3.0 source, `scripts/startup/bl_operators/image_as_planes.py` (GPL-2.0-or-later; names only)**: notes in `field-notes.md`.
