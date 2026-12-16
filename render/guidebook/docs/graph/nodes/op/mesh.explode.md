# mesh.explode

Render Box operation · `op:mesh.explode`

Makes the exploded view and the section cut an explainer film of a mechanism needs (NumPy on CPU).

- Source: ops.py (OPS['mesh.explode'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: mesh.explode, 装配爆炸视图

## Guidance

Makes the exploded view and the section cut an explainer film of a mechanism needs (NumPy on CPU). model is an .obj whose o / g groups are the parts; each moves out from the assembly's centre (or only along axis) by factor times its distance, eased over frames, stagger 0..1 starting them one after another in order (out or in) or order_names. section_point and section_normal cut every part with a plane and caps each cut. Writes out/exploded.obj (the end pose), out/explode.json (each part's offset a frame for blender.render's keyframes, volumes before and after, end-pose box overlaps), out/section.obj and out/section.svg when a section is asked, and out/report.json. Mates keep mating faces aligned through the move: mates (a .json list of {part, on, axis}) or mating touching (every pair whose faces touch within mate_tol, default 1e-4 of the assembly) moves each mated part relative to the part it sits on along one straight line, the given axis or the free direction its touching faces allow, so a lid lifts straight off and a gear slides along its shaft's axis at every frame; explode.json lists each mate's line, kind (face or slide), its largest off-axis drift over all frames, the end separation and whether it clears. Best for an exploded-view or assembly film of a product or mechanism. Not for proving parts never pass through each other on the way: use measure.clearance on the frames. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for exploded views and section cuts. Not for breaking into pieces: use mesh.fracture.

## Choice

- Best for: exploded views and section cuts
- Not for: breaking into pieces
- Instead: `mesh.fracture`
- Costs: cpu on cpu, start 45.0 s, 2.0 s per call (estimate)
- Limits: wall 600 s
- Evidence (best_for, row): ops.py OPS['mesh.explode'] guidance
- Evidence (costs, estimate): estimate: one pass over the triangles, plus a cut and ear clipping per part
- Evidence (limits, row): ops.py OPS['mesh.explode'] params and guidance
- Evidence (instead, row): ops.py OPS['mesh.fracture'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row mesh.explode: writes out/explode.json
- uses [Wavefront OBJ](../format/obj.md) (`format:obj`): ops.py row mesh.explode: writes out/exploded.obj
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row mesh.explode: its guidance names numpy

## Linked from

- [render-box-assembly-and-instruction-guide](../skill/render-box-assembly-and-instruction-guide.md) (`skill:render-box-assembly-and-instruction-guide`) uses this
- [render-box-exploded-view-assembly-film](../skill/render-box-exploded-view-assembly-film.md) (`skill:render-box-exploded-view-assembly-film`) uses this
- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this
- [render-pipeline-product-viz](../skill/render-pipeline-product-viz.md) (`skill:render-pipeline-product-viz`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Agrawala, Phan, Heiser, Haymaker, Klingner, Hanrahan and Tversky, Designing effective step-by-step assembly instructions (2003)](https://doi.org/10.1145/882262.882301) · Reviewed 2026-12-14 · Exploding parts outward from the assembly and showing them one after another is the visual form mesh.explode's stagger and order produce.
  **Limit** · A part's centre is its surface's area-weighted centre; a hollow or very uneven part may move along an unexpected line, so give axis or order.
- [Eberly, Triangulation by ear clipping (Geometric Tools)](https://www.geometrictools.com/Documentation/TriangulationByEarClipping.pdf) · Reviewed 2026-12-14 · The method mesh.explode uses to close each section cut.
  **Limit** · Ear clipping caps a simple loop; a cut whose loops nest (a tube) is capped as separate filled loops, not a ring.
- [Li, Agrawala, Curless and Salesin, Automated generation of interactive 3D exploded view diagrams (SIGGRAPH 2008)](https://doi.org/10.1145/1360612.1360700) · Reviewed 2026-12-14 · Moving each part relative to the part it rests on along a direction its contacts leave free is the explosion graph mesh.explode builds from mates or touching faces.
  **Limit** · Mates read the straight line out from faces that touch exactly; a sculpted mesh whose faces only nearly meet, or a part held by a snap fit or a thread, needs its axis given in mates.
