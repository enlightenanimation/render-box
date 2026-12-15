# Product-viz stage 1: intake

The kind owns this stage: the studio stages start from a story, product work starts from an object.

**For.** One model and one reference set that every later check compares with. **Takes.** CAD (STEP or a mesh) or
photos with measured sizes; label art as a flat image; the logo as vector; exact colours (hex or a physical swatch
photographed beside a grey card); the one thing the viewer should remember.

**Makes.** The clean model at real scale with a clean pivot; reference photos named by view; the colour list, each
surface with its colour and finish; the shot or still list.

**Operations.** `cad.build` for hard-surface parts from code; `blender.check` for scale, missing textures and object
counts; `model.preview` for a quick picture of a supplied file.

**Check that ends it.** Proportions equal the CAD or the measured photos (fix them now, before anything else); every
surface has a named colour and finish; the label art is flat and at print resolution.

**World holds.** The model, label art, logo and references under assets; the colour list and shot list as source.

**Usual failures.** Modelling by eye from a single photo. A label photographed curved and used as art. A screen on the
product left for a generator to draw.

**Hosted.** Code first. A product screen or label is placed by code and never shown to an image model.

**Ask the index.** How do I check a supplied mesh's scale? Which skill models a bottle from photos?
