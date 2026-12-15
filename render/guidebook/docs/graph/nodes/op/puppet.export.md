# puppet.export

Render Box operation · `op:puppet.export`

Exports a 2D cut-out puppet (puppet.render's rig, render.puppet_rig.v1, with every picture it names among the call's inputs) and its keyed curves (.curves.jsonl rows {part, ch, f, v}) so a game engine or a page plays it live.

- Source: ops.py (OPS['puppet.export'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: puppet.export, 骨骼动画导出龙骨格式

## Guidance

Exports a 2D cut-out puppet (puppet.render's rig, render.puppet_rig.v1, with every picture it names among the call's inputs) and its keyed curves (.curves.jsonl rows {part, ch, f, v}) so a game engine or a page plays it live. format dragonbones (default) writes out/skeleton_ske.json (DragonBones 5.5: one bone a part at its pivot, rest rotation and scale, linear rotate, translate and scale timelines, sprite keys as display swaps) with out/skeleton_tex.png and out/skeleton_tex.json, which the open DragonBones runtimes for Pixi, Phaser, Cocos and Unity read. format lottie writes out/animation.json (Bodymovin 5.7, every picture embedded, one image layer a part parented as the rig is), which lottie.render and lottie-web play; sprite keys are listed as dropped there. frames is the shortest length (default the last key). motion and face drivers are puppet.render's only: bake them to curves first. out/export.json says what was written and dropped. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for 2D puppets for a game engine or page. Not for rendering video: use puppet.render.

## Choice

- Best for: 2D puppets for a game engine or page
- Not for: rendering video
- Instead: `puppet.render`
- Costs: cpu on cpu, start 45.0 s, 1 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['puppet.export'] guidance
- Evidence (costs, estimate): design estimate, not a live call: Pillow packs or embeds the part pictures
- Evidence (limits, row): ops.py OPS['puppet.export'] params and guidance
- Evidence (instead, row): ops.py OPS['puppet.render'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [lottie-web](../tool/lottie-web.md) (`tool:lottie-web`): ops.py row puppet.export: its guidance names lottie-web

## Linked from

- [render-box-2d-sprite-tileset-and-ui-kit](../skill/render-box-2d-sprite-tileset-and-ui-kit.md) (`skill:render-box-2d-sprite-tileset-and-ui-kit`) uses this
- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-interactive-piece](../skill/render-box-interactive-piece.md) (`skill:render-box-interactive-piece`) uses this
- [render-pipeline-cut-out-2d](../skill/render-pipeline-cut-out-2d.md) (`skill:render-pipeline-cut-out-2d`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [pixi-dragonbones-runtime](../tool/pixi-dragonbones-runtime.md) (`tool:pixi-dragonbones-runtime`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [DragonBones data format 5.5 (DragonBonesJS repository)](https://github.com/DragonBones/DragonBonesJS) · Reviewed 2026-12-14 · puppet.export writes the DragonBones 5.5 armature (bones, slots, skins, timelines) and texture atlas JSON its MIT runtimes read; the Lottie path writes Bodymovin layers.
  **Limit** · Not yet opened in a DragonBones runtime or lottie-web on our side; meshes, IK and easing curves are not written.
