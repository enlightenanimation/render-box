# Architectural visualisation pipeline

Visualising a building from the architect's drawings: CAD intake, modelling, materials, cameras and paths, lighting, rendering, post and delivery.

Ask for it by: archviz studio, architectural walkthrough, real estate render, building flythrough. Lead skill: `skills/render-box-architecture-and-interior-walkthrough/SKILL.md`. Run the stages in order; a stage starts only when the gate before it passed, and a failed gate sends the work back to the stage that made it (`docs/loop.md`).

Customers ask for it as: architectural visualisation; architectural visualization; walkthrough; flythrough; fly-through; floor plan; interior render; exterior render; real estate; property video; house tour; visita virtual; visite virtuelle; 建筑漫游; 室内效果图; 建築ビジュアライゼーション; 건축 시각화; architectural render; floor plans; interior design; property marketing; before it is built; planned building; before construction; before we build; before it's built; not yet built; off plan; renovation; walk through the; tour of the; camera tour; virtual tour; show buyers; show the client.

Words and deliverables that point to it: architecture, architectural, archviz, house, home, interior, exterior, floorplan, architect, villa, property, facade, floorplans, bungalow, apartment, building, renovation, renovated, lobby, construction, architects, rooms, kitchen, terrace, garden, pool.

When a brief could also be another kind, ask: Is it a building or interior shown before or after it is built?

Kind skill, every stage in full: `skills/render-pipeline-archviz/SKILL.md`.

Project types that follow it: `architecture-and-interior-walkthrough` (whole).

Hosted maker decision for `architecture-and-interior-walkthrough`: mixed. Best for mood stills and early concepts. Not for a walkthrough whose dimensions must be right: use the code route (the 3D model).

## Stages

| # | Stage | Purpose | Skill | Operations (open route) | Hosted option | Gate | Hand-off |
|---|---|---|---|---|---|---|---|
| 1 | CAD and brief intake (`intake`) | Receive drawings or CAD, the views wanted and the design state. | `skills/render-pipeline-archviz/intake.md` | `cad.build`, `media.probe` | code route | dimensions checked against the drawings | CAD to modelling |
| 2 | Modelling (`modelling`) | Build the building and its context to the drawings. | `skills/render-box-architecture-and-interior-walkthrough/SKILL.md` | `procgen.room`, `cad.build`, `blender.check` | code route | model matches the drawings within tolerance | model to materials |
| 3 | Materials and furnishing (`materials`) | Apply the specified materials and dress the spaces. | `skills/render-box-materials/SKILL.md` | `material.synth` | code route | materials match the schedule samples | scene to cameras |
| 4 | Cameras and paths (`cameras`) | Set eye-level cameras and the walkthrough path. | `skills/render-pipeline-archviz/cameras.md` | `previs.render`, `blender.preview` | code route | client approves the views | cameras to lighting |
| 5 | Lighting and render (`lighting`) | Light by sun position and time of day and render. | `skills/render-studio-lighting/SKILL.md` | `blender.render` | code route | exposure within range; no fireflies (measure.visual) | renders to post |
| 6 | Post and compositing (`post`) | Composite people, sky and grade. | `skills/render-box-vfx-shot-on-footage/SKILL.md` | `ffmpeg.run`, `video.grade` | code route | client review | finals to delivery |
| 7 | Edit and conform (`edit`) | Replace the animatic piece by piece with finished shots and lock the cut. | `skills/render-studio-edit/SKILL.md` | `media.concat`, `video.transition`, `measure.cuts` | code route | picture lock: measure.cuts matches the cut list and the runtime | locked cut and timings to sound |
| 8 | Grade, master and deliver (`grade-deliver`) | Grade every shot to one look and write the masters the delivery asks for. | `skills/render-studio-grade-deliver/SKILL.md` | `video.grade`, `video.grade_match`, `media.transcode`, `media.verify` | code route | delivery gate: measure.grade within the look's ranges; media.verify passes every delivery file | delivered masters |
| 9 | Review and dailies (`review`) | Show each stage's work to the director at a fixed rhythm and record notes and approvals against versions. | `skills/render-studio-review/SKILL.md` | `media.evidence`, `measure.visual` | code route | each version is approved, or noted and sent back, before it feeds the next stage | approved versions to the next stage |

## Each round: what it needs, what it adds, and the world at its end

1. **CAD and brief intake.** Needs from the stage before: the request. In: CAD, drawings, brief. Out: checked CAD, view list. Owner: producer, archviz artist. Check that ends it: dimensions checked against the drawings. World at end: checked CAD, view list, added to the world.
2. **Modelling.** Needs from the stage before: CAD to modelling. In: CAD. Out: scene model. Owner: modeller. Check that ends it: model matches the drawings within tolerance. World at end: scene model, added to the world beside the outputs of stage 1.
3. **Materials and furnishing.** Needs from the stage before: model to materials. In: model, material schedule. Out: shaded scene. Owner: artist. Check that ends it: materials match the schedule samples. World at end: shaded scene, added to the world beside the outputs of stages 1 to 2.
4. **Cameras and paths.** Needs from the stage before: scene to cameras. In: shaded scene, view list. Out: cameras, path. Owner: artist. Check that ends it: client approves the views. World at end: cameras, path, added to the world beside the outputs of stages 1 to 3.
5. **Lighting and render.** Needs from the stage before: cameras to lighting. In: scene, cameras. Out: renders. Owner: lighter. Check that ends it: exposure within range; no fireflies (measure.visual). World at end: renders, added to the world beside the outputs of stages 1 to 4.
6. **Post and compositing.** Needs from the stage before: renders to post. In: renders. Out: final stills and film. Owner: compositor. Check that ends it: client review. World at end: final stills and film, added to the world beside the outputs of stages 1 to 5.
7. **Edit and conform.** Needs from the stage before: finals to delivery. In: animatic, finished shots. Out: locked cut (EDL or timeline), picture-lock movie. Owner: editor. Check that ends it: picture lock: measure.cuts matches the cut list and the runtime. World at end: locked cut (EDL or timeline), picture-lock movie, added to the world beside the outputs of stages 1 to 6.
8. **Grade, master and deliver.** Needs from the stage before: locked cut and timings to sound. In: locked cut, final mix. Out: graded master, delivery files. Owner: colourist, finishing. Check that ends it: delivery gate: measure.grade within the look's ranges; media.verify passes every delivery file. World at end: graded master, delivery files, added to the world beside the outputs of stages 1 to 7.
9. **Review and dailies.** Needs from the stage before: delivered masters. In: versioned renders from every stage. Out: notes per shot and version, approvals. Owner: director, supervisors, production coordinator. Check that ends it: each version is approved, or noted and sent back, before it feeds the next stage. World at end: notes per shot and version, approvals, added to the world beside the outputs of stages 1 to 8.

## Studio practice, from published sources

- **Brief and references.** purpose: Collect drawings, models, materials, references, deliverables, deadline and revision terms.
- **Quote and schedule.** purpose: Agree number of views, resolution and milestones before work.
- **Scene and source cleanup.** purpose: Clean, repair and rebuild the supplied geometry and build the 3D scene.
- **Camera angles.** purpose: Propose views that show the design; angles decide how scale and intent read. gate: The client approves camera angles on grey models, when changes cost nothing.
- **Materials and lighting.** purpose: Add textures, decor and lighting scenarios.
- **Revision rounds.** purpose: Apply client comments made on the images. gate: Two revision rounds in the studios read; the second confirms the final render.
- **Final renders.** purpose: Render at full resolution.
- **Post-production and delivery.** purpose: Composite render passes, grade and retouch, then deliver. gate: The job ends on client approval.

Sources:

- The process and communication in archviz process (FlyingArchitecture (studio), 2021): https://flyingarchitecture.com/blog/the-process-and-communication-in-archviz-process
- Interior 3D rendering project workflow (ArchiCGI (studio), ): https://archicgi.com/cgi-services/interior-3d-rendering-project-workflow-process/
- Architectural rendering process (Maverick Frame (studio), ): https://www.maverickframe.com/blog/architectural-rendering-process/
