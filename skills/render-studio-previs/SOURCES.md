# Sources

All text in this skill is our own. Sources were read for method only; nothing was copied.

- blender-kitchen, https://github.com/0xMulight/blender-kitchen, MIT: plan every object's position and bounding box before geometry, metric units and numbered collections, then a render-and-inspect self-check loop.
- The Scene Language, https://github.com/zzyunzhi/scene-language, MIT: a scene written as a hierarchical program of named parts that an interpreter turns into geometry.
- MeshCoder, https://github.com/ZhaoyangLyu/MeshCoder, MIT (code; weights and data unchecked): part-segmented Blender code is what makes later edits to one part possible.
- CLI-Anything, https://github.com/HKUDS/CLI-Anything, Apache-2.0: headless software driven from a command line with JSON output and tests that fail loudly when the backend is missing.
- blender-mcp, https://github.com/ahujasid/blender-mcp, MIT: the "scene info" and "look" ideas; its desktop socket server is not used.
- SceneCraft, https://arxiv.org/abs/2403.01248, paper (code not released, licence not stated): layout constraints scored from the scene itself, then a vision critic, then a script edit.
- BlenderGym, https://blendergym.github.io, licence unstated: vision verifiers trail people on lighting and colour, so light is measured, not judged.
- create-blender-story-video, https://github.com/yoruuuchan/create-blender-story-video, MIT: hash-bound approved scenes and frame-sequence verification before a shot counts as done.
- Previs research report and follow-up on making video models follow a previs (this project's research folder, our own text): who gets previs, render tiers, reference-clip limits for route B (MP4, 2-15 s, 50 MB).
- Blender, https://www.blender.org, GPL (run as a separate program, never linked): Cycles CPU, bpy, markers bound to cameras.
- This repository's licence rule: a file that imports `bpy` is GPL-3.0-or-later and never lives here (ours are in render-box-blender, and the export refuses one), which is why the shipped check scripts are numpy-only and the Blender scripts stay the agent's own.
