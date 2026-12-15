# Product visualisation pipeline

A product film or stills from the manufacturer's CAD: intake, look development, lighting, cameras and animation, rendering, compositing, edit and delivery.

Ask for it by: product render, product launch film, CGI product shot, packshot animation. Lead skill: `skills/render-box-product-ad/SKILL.md`. Run the stages in order; a stage starts only when the gate before it passed, and a failed gate sends the work back to the stage that made it (`docs/loop.md`).

Customers ask for it as: product render; product renders; product visuals; product shot; packshot; turntable; product spin; e-commerce images; hero shot of; product stills; rendu produit; render de producto; 产品渲染; 产品展示; 商品レンダリング; 제품 렌더링; рендер продукта; product film; launch film; cgi product; product on white; product animation; render our product; product photos; cad model; hero render; product renders on white; e-commerce renders; renders of our; render of our; shop page; product page; online store; online shop; webshop; store listing; marketplace listing; product images; product imagery; from the cad; from our cad.

Words and deliverables that point to it: product, products, packshot, turntable, cad, ecommerce, catalogue, catalog, renders, webshop, listing, bottle, packaging, sku.

When a brief could also be another kind, ask: Is the product itself the subject, rendered accurately from its model or photos?

Kind skill, every stage in full: `skills/render-pipeline-product-viz/SKILL.md`.

Project types that follow it: `3d-print-and-cad-part` (stages intake), `assembly-and-instruction-guide` (whole), `exploded-view-assembly-film` (whole).

Styles whose craft follows it: `glass-and-liquid-gloss`. A style's own changes to each stage are on its page under Production.

Hosted maker decision for `product-ad`: mixed. Best for scenes, light and motion around the product, sent with the product photos as references. Not for the label, logo or exact model, which a generator can redraw: measure the label against the reference; when it fails, use the code route (the 3D product from its model).

## Stages

| # | Stage | Purpose | Skill | Operations (open route) | Hosted option | Gate | Hand-off |
|---|---|---|---|---|---|---|---|
| 1 | CAD intake (`intake`) | Receive CAD and true colour and finish references. | `skills/render-pipeline-product-viz/intake.md` | `cad.build`, `blender.check` | code route | model matches the CAD; colours match the references | model to look development |
| 2 | Look development (`lookdev`) | Build materials that match the real product. | `skills/render-pipeline-product-viz/lookdev.md` | `material.synth`, `blender.preview` | code route | turntable matches the reference photos | shaded model to lighting |
| 3 | Lighting (`lighting`) | Light for the product's form and finish. | `skills/render-studio-lighting/SKILL.md` | `blender.preview` | code route | highlights describe the form; label legible | scene to cameras |
| 4 | Cameras and animation (`animation`) | Design the camera moves and product animation. | `skills/render-studio-animation/SKILL.md` | `blender.preview`, `previs.render`, `liquid.surface` | video from references | client approves the moves | scene to render |
| 5 | Render and compositing (`render`) | Render passes and composite. | `skills/render-studio-shots/SKILL.md` | `blender.render`, `ffmpeg.run` | code route | product colour within tolerance of the reference | frames to edit |
| 6 | Edit and conform (`edit`) | Replace the animatic piece by piece with finished shots and lock the cut. | `skills/render-studio-edit/SKILL.md` | `media.concat`, `video.transition`, `measure.cuts` | code route | picture lock: measure.cuts matches the cut list and the runtime | locked cut and timings to sound |
| 7 | Voice, score, effects and mix (`sound`) | Record or make the voices, write the score to the cut, add effects and mix to a loudness target. | `skills/render-studio-mix/SKILL.md` | `audio.speak`, `score.from_cuts`, `sound.cues`, `mix.build`, `audio.loudness` | speech; music; sound effect | mix gate: integrated loudness and true peak at the target (audio.loudness), dialogue lines checked (audio.line_check) | mix stems to finishing |
| 8 | Grade, master and deliver (`grade-deliver`) | Grade every shot to one look and write the masters the delivery asks for. | `skills/render-studio-grade-deliver/SKILL.md` | `video.grade`, `video.grade_match`, `media.transcode`, `media.verify` | code route | delivery gate: measure.grade within the look's ranges; media.verify passes every delivery file | delivered masters |
| 9 | Review and dailies (`review`) | Show each stage's work to the director at a fixed rhythm and record notes and approvals against versions. | `skills/render-studio-review/SKILL.md` | `media.evidence`, `measure.visual` | code route | each version is approved, or noted and sent back, before it feeds the next stage | approved versions to the next stage |

## Each round: what it needs, what it adds, and the world at its end

1. **CAD intake.** Needs from the stage before: the request. In: CAD, colour references. Out: clean model. Owner: CG artist. Check that ends it: model matches the CAD; colours match the references. World at end: clean model, added to the world.
2. **Look development.** Needs from the stage before: model to look development. In: model, references. Out: shaded model. Owner: look-dev artist. Check that ends it: turntable matches the reference photos. World at end: shaded model, added to the world beside the outputs of stage 1.
3. **Lighting.** Needs from the stage before: shaded model to lighting. In: shaded model. Out: lit scene. Owner: lighter. Check that ends it: highlights describe the form; label legible. World at end: lit scene, added to the world beside the outputs of stages 1 to 2.
4. **Cameras and animation.** Needs from the stage before: scene to cameras. In: lit scene, board. Out: animated scene. Owner: animator. Check that ends it: client approves the moves. World at end: animated scene, added to the world beside the outputs of stages 1 to 3.
5. **Render and compositing.** Needs from the stage before: scene to render. In: animated scene. Out: final frames. Owner: lighter, compositor. Check that ends it: product colour within tolerance of the reference. World at end: final frames, added to the world beside the outputs of stages 1 to 4.
6. **Edit and conform.** Needs from the stage before: frames to edit. In: animatic, finished shots. Out: locked cut (EDL or timeline), picture-lock movie. Owner: editor. Check that ends it: picture lock: measure.cuts matches the cut list and the runtime. World at end: locked cut (EDL or timeline), picture-lock movie, added to the world beside the outputs of stages 1 to 5.
7. **Voice, score, effects and mix.** Needs from the stage before: locked cut and timings to sound. In: locked cut, script. Out: dialogue stems, score, effects, final mix. Owner: sound designer, composer, mixer. Check that ends it: mix gate: integrated loudness and true peak at the target (audio.loudness), dialogue lines checked (audio.line_check). World at end: dialogue stems, score, effects, final mix, added to the world beside the outputs of stages 1 to 6.
8. **Grade, master and deliver.** Needs from the stage before: mix stems to finishing. In: locked cut, final mix. Out: graded master, delivery files. Owner: colourist, finishing. Check that ends it: delivery gate: measure.grade within the look's ranges; media.verify passes every delivery file. World at end: graded master, delivery files, added to the world beside the outputs of stages 1 to 7.
9. **Review and dailies.** Needs from the stage before: delivered masters. In: versioned renders from every stage. Out: notes per shot and version, approvals. Owner: director, supervisors, production coordinator. Check that ends it: each version is approved, or noted and sent back, before it feeds the next stage. World at end: notes per shot and version, approvals, added to the world beside the outputs of stages 1 to 8.

## Studio practice, from published sources

- **Brief and references.** purpose: Agree what the images are for, style, deadline, deliverables, formats and revision rounds.
- **Import and check the model.** purpose: Bring in CAD or 3D data keeping dimensions, assembly and surfaces.
- **Clean or build geometry.** purpose: Remove hidden parts and duplicates, fix normals, group by material, or model from scratch. gate: Client checks the grey model against drawings, the cheapest moment to catch mistakes.
- **Camera angles.** purpose: Lock angles and framing with grey renders before detail.
- **Lighting.** purpose: Set key, fill, rim and environment light to show shape and materials.
- **Materials and textures.** purpose: Assign physically based materials matched to real samples. gate: Compare each finish with references side by side.
- **Draft renders and revision.** purpose: Share low-cost previews and apply markups before the final render. gate: Look confirmed before final output.
- **Final render.** purpose: Render stills, spins or animation at full quality, with passes.
- **Post and delivery.** purpose: Correct colour and make versions for each channel.

Sources:

- Product Visualization Workflow: From CAD Model to Final Marketing Render (Motion Media, ): https://www.motionmedia.com/mm-blog/product-visualization-workflow
- Product Rendering Workflow (chapter 16) (CGIFurniture, 2026): https://cgifurniture.com/3d-rendering-guide/cgi-project-workflow-organization/
- 3D Rendering Process (7CGI, ): https://7cgi.com/3d-rendering-process/
