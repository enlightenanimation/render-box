# Product-viz stage 2: look development

The kind owns this stage: matching a real object is not the film look of `render-studio-look-dev`.

**For.** Materials that read as the real product under neutral light. **Takes.** The clean model, the references, the
colour list. **Makes.** The shaded model and a turntable on a neutral grey ground.

**Operations.** `material.synth` for tileable surfaces from named real materials; `blender.preview` for the
turntable; `measure.visual` of a front-on label crop against the label art.

**Settings.** The label as an image on the surface, never 3D text. Glass and liquid with real thickness: index of
refraction 1.33 for water, 1.45 to 1.52 for glass. One neutral light set for lookdev, kept apart from the hero light.

**Check that ends it.** The label reads in its art's order on the bottle (bands down the centre column); each brand
colour within delta E 5 of its reference after white-balancing on the label's own paper (the grey-card rule), with
the view transform Standard, the exposure set so the paper sits under clip and the label's material as matte as
the real stock; the turntable shows no stretched
texture at any angle. A curved label never scores against flat art by structure: compare colour and order.

**World holds.** The material script and the turntable recipe. Colourways are branches of this script.

**Usual failures.** Judging materials under the dramatic hero light, then losing the colour at delivery. Glass with no
thickness. Brand colour pushed by the grade later.

**Hosted.** Code first for label, screen and brand colours. A generator may propose a backdrop mood.

**Ask the index.** How do I match brushed aluminium to a reference photo? What makes glass read as thick?
