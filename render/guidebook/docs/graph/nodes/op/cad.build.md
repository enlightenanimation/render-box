# cad.build

Render Box operation · `op:cad.build`

A parametric CAD part from code: the call's Python script runs build123d (Apache-2.0) on the OCCT kernel and binds result to what it made (a Part, Solid or Compound, a BuildPart, or a list of shapes); units are millimetres.

- Source: ops.py (OPS['cad.build'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: cad.build, parametric CAD, solid modeling, 参数化建模
- 'parametric cad' also names, in rank order: `tool:freecad`, `repo:materializr-cad/materializr`

## Guidance

A parametric CAD part from code: the call's Python script runs build123d (Apache-2.0) on the OCCT kernel and binds result to what it made (a Part, Solid or Compound, a BuildPart, or a list of shapes); units are millimetres. Writes out/model.step (the exact B-rep), out/model.stl (its tessellation), out/preview.png (F3D, BSD-3-Clause, looking from view: iso by default, front, side or top) and out/facts.json (render.cad_facts.v1: validity, solid, shell, face and edge counts, open shells, volume, area, centre of mass, bounds and size, and the STL's boundary and non-manifold edges). out/metrics.json judges them against the spec in the call's params, every check a blocker: valid (OCCT's BRepCheck), solid (at least one, or exactly solids), watertight (every shell closed and the STL a closed surface), volume (positive, and within volume_tolerance, a fraction, default 0.01, of volume), bounds (finite, and each X, Y, Z extent within size_tolerance, default 0.1 mm, of size) and preview. A script that raises, or binds no result, fails the call with its traceback in the log; a part that misses its spec still exits 0 with the failing checks named. The script runs with its inputs beside it and no network. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for parametric CAD parts from build123d code. Not for dimensioned drawings: use cad.drawing.

## Choice

- Best for: parametric CAD parts from build123d code
- Not for: dimensioned drawings
- Instead: `cad.drawing`
- Costs: cpu on cpu, start 45.0 s, 15 s per call (estimate)
- Limits: wall 900 s
- Evidence (best_for, row): ops.py OPS['cad.build'] guidance
- Evidence (costs, estimate): design estimate: the CAD interpreter's start (OCCT and VTK load in a few seconds), the script's own build, the STEP and STL written and an F3D software render; 
- Evidence (limits, row): ops.py OPS['cad.build'] params and guidance
- Evidence (instead, row): ops.py OPS['cad.drawing'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row cad.build: writes out/facts.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row cad.build: writes out/preview.png
- uses [STEP (ISO 10303)](../format/step.md) (`format:step`): ops.py row cad.build: writes out/model.step
- uses [STL](../format/stl.md) (`format:stl`): ops.py row cad.build: writes out/model.stl
- uses [build123d](../tool/build123d.md) (`tool:build123d`): ops.py row cad.build: its guidance names build123d
- uses [f3d](../tool/f3d.md) (`tool:f3d`): ops.py row cad.build: its guidance names f3d

## Linked from

- [Drive browser CAD through MCP with checkpoints and spec checks](../method/drive-browser-cad-through-mcp-with-checkpoints-and-spec-checks.md) (`method:drive-browser-cad-through-mcp-with-checkpoints-and-spec-checks`) alternative to this
- [LuaCAD](../repo/ad-si--luacad.md) (`repo:ad-si/luacad`) alternative to this
- [text-to-cad](../repo/earthtojake--text-to-cad.md) (`repo:earthtojake/text-to-cad`) alternative to this
- [cad-skill](../repo/flowful-ai--cad-skill.md) (`repo:flowful-ai/cad-skill`) alternative to this
- [sdf (Python)](../repo/fogleman--sdf.md) (`repo:fogleman/sdf`) uses this
- [ShapeScript](../repo/nicklockwood--shapescript.md) (`repo:nicklockwood/shapescript`) alternative to this
- [replicad](../repo/sgenoud--replicad.md) (`repo:sgenoud/replicad`) alternative to this
- [nurb](../repo/shpigford--nurb.md) (`repo:shpigford/nurb`) alternative to this
- [csgrs (Hyper geometry stack)](../repo/timschmidt--csgrs.md) (`repo:timschmidt/csgrs`) alternative to this
- [render-box-3d-assets](../skill/render-box-3d-assets.md) (`skill:render-box-3d-assets`) uses this
- [render-box-3d-code-eval](../skill/render-box-3d-code-eval.md) (`skill:render-box-3d-code-eval`) uses this
- [render-box-3d-game-ready-model-and-prop](../skill/render-box-3d-game-ready-model-and-prop.md) (`skill:render-box-3d-game-ready-model-and-prop`) uses this
- [render-box-3d-print-and-cad-part](../skill/render-box-3d-print-and-cad-part.md) (`skill:render-box-3d-print-and-cad-part`) uses this
- [render-box-architecture-and-interior-walkthrough](../skill/render-box-architecture-and-interior-walkthrough.md) (`skill:render-box-architecture-and-interior-walkthrough`) uses this
- [render-box-benchmark-environments](../skill/render-box-benchmark-environments.md) (`skill:render-box-benchmark-environments`) uses this
- [render-box-benchmark-task-with-verifier](../skill/render-box-benchmark-task-with-verifier.md) (`skill:render-box-benchmark-task-with-verifier`) uses this
- [render-box-course-lab-and-tutorial](../skill/render-box-course-lab-and-tutorial.md) (`skill:render-box-course-lab-and-tutorial`) uses this
- [render-box-engineering-report-with-plots](../skill/render-box-engineering-report-with-plots.md) (`skill:render-box-engineering-report-with-plots`) uses this
- [render-box-exploded-view-assembly-film](../skill/render-box-exploded-view-assembly-film.md) (`skill:render-box-exploded-view-assembly-film`) uses this
- [render-box-geometry-clean-up-meshing-and-case-setup](../skill/render-box-geometry-clean-up-meshing-and-case-setup.md) (`skill:render-box-geometry-clean-up-meshing-and-case-setup`) uses this
- [render-box-hardware-design-check](../skill/render-box-hardware-design-check.md) (`skill:render-box-hardware-design-check`) uses this
- [render-box-interactive-simulation-demo](../skill/render-box-interactive-simulation-demo.md) (`skill:render-box-interactive-simulation-demo`) uses this
- [render-box-parameter-sweep-and-design-optimisation](../skill/render-box-parameter-sweep-and-design-optimisation.md) (`skill:render-box-parameter-sweep-and-design-optimisation`) uses this
- [render-box-parameter-sweep-robustness-and-design-optimisation](../skill/render-box-parameter-sweep-robustness-and-design-optimisation.md) (`skill:render-box-parameter-sweep-robustness-and-design-optimisation`) uses this
- [render-box-procedural](../skill/render-box-procedural.md) (`skill:render-box-procedural`) uses this
- [render-box-product-ad](../skill/render-box-product-ad.md) (`skill:render-box-product-ad`) uses this
- [render-box-real-to-sim-reconstruction](../skill/render-box-real-to-sim-reconstruction.md) (`skill:render-box-real-to-sim-reconstruction`) uses this
- [render-box-real-to-sim-reconstruction-and-scene-capture](../skill/render-box-real-to-sim-reconstruction-and-scene-capture.md) (`skill:render-box-real-to-sim-reconstruction-and-scene-capture`) uses this
- [render-box-robot-or-mechanism-model](../skill/render-box-robot-or-mechanism-model.md) (`skill:render-box-robot-or-mechanism-model`) uses this
- [render-box-scene-and-task-environment](../skill/render-box-scene-and-task-environment.md) (`skill:render-box-scene-and-task-environment`) uses this
- [render-box-synthetic-dataset-with-labels](../skill/render-box-synthetic-dataset-with-labels.md) (`skill:render-box-synthetic-dataset-with-labels`) uses this
- [render-pipeline-archviz](../skill/render-pipeline-archviz.md) (`skill:render-pipeline-archviz`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-product-viz](../skill/render-pipeline-product-viz.md) (`skill:render-pipeline-product-viz`) uses this
- [Photoreal 3D](../style/photoreal-3d.md) (`style:photoreal-3d`) uses this
- [Articulated objects and furniture](../system/articulated-objects-and-furniture.md) (`system:articulated-objects-and-furniture`) uses this
- [Custom mechanism, actuator and home-built robot](../system/custom-mechanism-actuator-and-home-built-robot.md) (`system:custom-mechanism-actuator-and-home-built-robot`) uses this
- [Factory cell, conveyor and warehouse](../system/factory-cell-conveyor-and-warehouse.md) (`system:factory-cell-conveyor-and-warehouse`) uses this
- [Fixed-base arm and gripper](../system/fixed-base-arm-and-gripper.md) (`system:fixed-base-arm-and-gripper`) uses this
- [Humanoid](../system/humanoid.md) (`system:humanoid`) uses this
- [Structures under load](../system/structures-under-load.md) (`system:structures-under-load`) uses this
- [Wheeled and tracked robot](../system/wheeled-and-tracked-robot.md) (`system:wheeled-and-tracked-robot`) uses this
- [CadQuery](../tool/cadquery.md) (`tool:cadquery`) alternative to this
- [FreeCAD](../tool/freecad.md) (`tool:freecad`) alternative to this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [build123d upstream project](https://github.com/build123d/build123d) · Reviewed 2026-12-12 · For cad.build, pin build123d and the geometry kernel. For four non-overlapping cylindrical through-holes entirely inside a plate, subtract each hole’s cross-sectional area times plate thickness from the uncut volume.
  **Limit** · Volume alone cannot locate the holes. Check positions, diameters, units and exported solid validity.
- [Open CASCADE BRepCheck_Analyzer reference](https://dev.opencascade.org/doc/refman/html/class_b_rep_check___analyzer.html) · Reviewed 2026-12-12 · cad.build uses the OCCT shape analyzer on the script result. Review solid count, volume and size against the requested checks, then inspect the exported STL independently.
  **Limit** · The open Docker CAD toolchain requires amd64. B-rep validity and watertight tessellation are separate checks. Neither establishes manufacturing tolerances or strength.
