# Compile a reference image into a game asset through a receipt ledger

Method · `method:compile-a-reference-image-into-a-game-asset-through-a-receipt-ledger`

Treat the approved reference image as immutable; AI stages produce isolated candidates; each stage is promoted only with hashed evidence and a named reviewer, and an audit checks hashes and stage order.

- Source: https://github.com/raydestar/reference-asset-compiler
- Also called: evidence ledger, image to 3d pipeline, rac audit, reference asset compiler

## When to use

Turning concept art into a rigged, textured, engine-verified asset with AI geometry and texture models.

## Decide

Keep geometry, texture, articulation and runtime selection independent; no texturing or rigging before fixed-view modelling approval.

## Inputs

Approved reference image, intake manifest, routing profile, GPU workstation.

## Method

Create an immutable workspace; plan a route; run one geometry attempt after a preflight; record each reviewed stage with evidence files and approver; freeze cleanup and retopology receipts bound to input and output meshes; prove deformation and cooked-runtime behaviour in the engine; audit before reporting readiness.

## Expected artifact

Per-asset ledger, receipts and an engine-verified package.

## Check

Ledger audit returns complete; silhouette metrics used only as regression evidence.

## Failure clue

Auto-retrying crashed inference; overwriting a prior candidate; claiming readiness without runtime proof.

## Provenance

raydestar/reference-asset-compiler skills/reference-asset-compiler/SKILL.md, CLAUDE.md

## Links

- part of [reference-asset-compiler](../repo/raydestar--reference-asset-compiler.md) (`repo:raydestar/reference-asset-compiler`)
- requires [blender](../tool/blender.md) (`tool:blender`)
- requires [ComfyUI](../tool/comfyui.md) (`tool:comfyui`)
- requires [Unreal Engine](../tool/unreal-engine.md) (`tool:unreal-engine`)
- verifies [glTF binary (GLB)](../format/glb.md) (`format:glb`)

## Linked from

- [Reference Asset Compiler ledger audit](../verifier/rac-ledger-audit.md) (`verifier:rac-ledger-audit`) verifies this
