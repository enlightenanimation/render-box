# human.build

Render Box operation · `op:human.build`

Builds one open human figure in the image's Blender with MPFB2 (GPL-3.0-or-later) from the MakeHuman CC0 assets.

- Source: ops.py (OPS['human.build'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: digital human, human.build, parametric character, 数字人建模

## Guidance

Builds one open human figure in the image's Blender with MPFB2 (GPL-3.0-or-later) from the MakeHuman CC0 assets. cast is a small JSON file (render.human_cast.v1, worker/human_cast.py): name; body, MakeHuman's macros from 0 to 1 (gender 0 female to 1 male, age 0.5 is 25 years, muscle, weight, height, proportions, and african, asian, caucasian together or not at all); skin (a .mhmat from the pack's skins, required); hair, proxy, eyes, eyebrows, eyelashes, teeth, tongue (file names from the pack; the face parts default to its plain ones); clothes (up to 8 .mhclo); rig, one of game_engine (default), default, default_no_toes, mixamo. The body always carries the 52 ARKit face shape keys under face.from_audio's names, so its face.json, or face-layers' track, keys straight on. Writes out/<name>.blend, out/<name>.glb (skinned, helpers baked away, 52 morph targets) and out/report.json (render.human_facts.v1: height_m, joints, which ARKit keys the body and the GLB carry, seconds); a body missing any key fails the call FACE_KEYS_MISSING. An image without MPFB2 refuses NOT_IN_IMAGE. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row human.build: its guidance names Blender

## Linked from

- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [render-studio-previs](../skill/render-studio-previs.md) (`skill:render-studio-previs`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Khronos glTF 2.0 specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) · Reviewed 2026-12-12 · For human.build, open the exported GLB in a second reader. Check joint and bind-matrix order, inspect target deltas and vary morph weights to test deformation.
  **Limit** · The required expression list belongs to the character contract. A valid GLB may have absent or ineffective controls.
