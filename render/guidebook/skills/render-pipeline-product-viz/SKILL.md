---
name: render-pipeline-product-viz
description: The whole production pipeline of product visualisation, in order - CAD and reference intake, look development against the real product, lighting for form and finish, cameras and product animation, render, edit, sound, grade and delivery, review - each stage a round on one world with its operations, settings, the measured check that ends it and what the world then holds. Load it first for packshots, turntables, colourway sets, feature films and e-commerce stills of a physical product; it names the skill that does each stage's build.
---

# Product visualisation: the pipeline

A product visualisation shows a real object truthfully: its shape, colours, finish and label are the facts, and every
stage answers to the references taken at intake. Work as rounds on one world (`render-box-worlds`): each stage writes
source only, renders once, ends on its measured check and is kept or branched. The scene build lives in
`render-box-product-ad` (steps for modelling, materials, look frame, moves); this skill orders the stages, sets each
gate and says what passes. The stage ids are pipeline-build's for the kind `product-viz`.

Styles: Photoreal 3D, Glass and liquid gloss, Abstract 3D motion design and Stylized 3D are the usual ones. What a
chosen style changes at each stage is read from `docs/styles/<style-slug>.md`, section Production, before lookdev.

## Stage order

| # | Stage | Makes | Build skill | Check that ends it |
|---|---|---|---|---|
| 1 | intake | clean model, reference set, colour list | this folder, `intake.md` | model proportions equal the CAD or photos |
| 2 | lookdev | shaded model, turntable | this folder, `lookdev.md` | label and colours match the references |
| 3 | lighting | lit scene, one look frame | `render-studio-lighting` (method) | highlights describe the form; label legible |
| 4 | animation | cameras and moves | `render-box-product-ad` steps 4 onward | moves approved in grey; cut times hold |
| 5 | render | final frames and stills | `render-studio-shots` (route A) | no noise in glass; colour holds |
| 6 | edit | the cut | `render-studio-edit` | cuts on the beat plan |
| 7 | sound | music, designed sounds, mix | `render-studio-mix` | loudness and peaks pass |
| 8 | grade-deliver | masters in every ratio | `render-studio-grade-deliver` | files decode at size; safe areas hold |
| 9 | review | notes and approvals per version | `render-studio-review` when present | each note answered on a version |

Stills-only jobs (packshots, colourways, e-commerce) skip 4, 6 and 7. A colourway is a branch at stage 2, never a
second scene.

## 1. CAD intake (`intake`)
For: one model and one reference set every check compares with. Takes: CAD or a mesh, or photos with measured sizes;
label art as a flat image; the logo as vector; exact brand colours. Makes: the clean model at real scale, the
reference photos, the colour list. Ops: `cad.build` for hard-surface parts, `blender.check` for scale and missing
textures, `model.preview` for a quick look. Check: proportions equal the CAD or the measured photos; every surface has
a named colour. Detail: `intake.md`. Hosted: code first (the shape is a fact). Ask: how do I import a STEP
file and check its scale? Sources: SOURCES.md, stage 1.

## 2. Look development (`lookdev`)
For: materials that read as the real product. Takes: the clean model, references. Makes: the shaded model and a
turntable. Ops: `material.synth`, `blender.preview`, `measure.visual` of a front-on label crop against the label art.
Settings: the label is an image on the surface, never 3D text; glass and liquid with real thickness, index of
refraction 1.33 for water and 1.45 to 1.52 for glass. Check: label crop scores 0.8 or more; each brand colour within
delta E 5 of its reference. Detail: `lookdev.md`. Hosted: code first for the label and any screen. Ask: how do
I match brushed aluminium to a photo? Sources: stage 2.

## 3. Lighting (`lighting`)
For: light that describes the form and finish. Takes: the shaded model. Makes: the lit scene, one look frame.
Ops: `blender.preview`, then `blender.render` for the look frame; `measure.grade` for levels and clipping.
Settings: a large soft key, a rim and a top fill on a seamless or a simple set. Check: the product separates from the
ground; no clipped highlight on the label; the look frame is approved before any motion. Hosted: code first.
Ask: how do I light a glossy black product so its edges read? Sources: stage 3.

## 4. Cameras and animation (`animation`)
For: the moves that show the one thing to remember. Takes: the lit scene and a board of five to eight moves (orbit,
macro detail, exploded view, feature callout, in-use moment, pack shot). Makes: cameras and product animation timed
to the beat plan. Ops: `blender.preview` in grey; `mesh.explode` for exploded views; a pour or cloth only as `render-box-product-ad` lists under simulated elements that work today.
Check: framing and cut times approved in grey before look renders; nothing passes through anything. Hosted: generator
first for an in-use moment with people, from the look frame as reference, judged by the same label check; the product
itself stays rendered. Ask: how do I explode a product along its assembly axes? Sources: stage 4.

## 5. Render and compositing (`render`)
For: final frames. Takes: the approved moves. Makes: frames and stills. Ops: `blender.render`; `measure.visual` of a
low-sample frame against a high-sample frame. Check: no visible noise in glass or liquid; label crop still 0.8 at the
pack shot. Point: `render-studio-shots` for takes and budget.

## 6. Edit and conform (`edit`)
Point: `render-studio-edit`. Product change: brand and product present from the opening seconds; the pack shot held
at least 1.5 seconds. Ops: `media.concat`, `measure.cuts` against the beat plan. Check: cuts equal the plan.

## 7. Voice, score, effects and mix (`sound`)
Point: `render-studio-mix`. Product change: a bed at a known tempo (`music.render`) so beat times are arithmetic;
designed sounds for clicks, pours and reveals (`sound.design`). Check: the mix passes its blockers.

## 8. Grade, master and deliver (`grade-deliver`)
Point: `render-studio-grade-deliver`. Product change: 16:9, 1:1 and 9:16 from one scene, every type inside each
platform's safe area (`measure.layout` with a 5 percent margin); e-commerce stills on the ground the store asks for.
Ops: `video.reframe` only when a person is in frame, else `media.transcode`; `media.verify`. Check: every file decodes
at its size.

## 9. Review and dailies (`review`)
For: notes against versions. Ops: `measure.visual` against the parent version. Check: every note names a version; the
client's yes on the look frame (stage 3) and the finals (stage 8) are the two signed gates.

## Order of rounds when unsure

Grey shapes with final timing, then one look frame, then callouts or the exploded view, then a simulated element,
then rim light and backdrop, then sound and the end card.

## Where to read more

Scene steps, simulated elements and the style table: `render-box-product-ad`. Exploded sequences: 
`render-box-exploded-view-assembly-film`. Packaging flats: `render-box-packaging-and-label-design`. SOURCES.md marks
each stage that has no practitioner source yet.
