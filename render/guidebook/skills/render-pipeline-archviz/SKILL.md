---
name: render-pipeline-archviz
description: The whole production pipeline of an architectural visualisation, in order - intake of drawings, modelling to the plan, materials and furnishing, cameras and the walkthrough path, daylight and render, post, edit, grade and delivery, review - each stage a round on one world with its operations, settings, the measured check that ends it and what the world then holds. Load it first for any archviz job (stills set, walkthrough, day and night pair, renovation before and after); it names the skill that does each stage's build.
---

# Architectural visualisation: the pipeline

An archviz job sells or explains a building that does not exist yet. The drawings are the truth: every stage after
intake answers to them. Work as rounds on one world (`render-box-worlds`): each stage writes source only, renders
once, ends on its measured check and is kept or branched. The build steps for the rooms themselves live in
`render-box-architecture-and-interior-walkthrough`; this skill orders the stages, sets each gate and says what passes.
The stage ids are pipeline-build's for the kind `archviz`.

Styles: Photoreal 3D is the default. What a chosen style changes at each stage is read from the style's page,
`docs/styles/<style-slug>.md`, section Production, before the materials and lighting rounds.

## Stage order

| # | Stage | Makes | Build skill | Check that ends it |
|---|---|---|---|---|
| 1 | intake | rooms file, view list, assumptions list | this folder, `intake.md` | plan drawn back equals the source |
| 2 | modelling | shell and context model | `render-box-architecture-and-interior-walkthrough` steps 1-2 | sizes equal the rooms file within 2 cm |
| 3 | materials | material schedule applied, furniture placed | `render-box-materials`, the walkthrough skill steps 4-5 | no visible repeat; schedule matched |
| 4 | cameras | still cameras and the route | this folder, `cameras.md` | verticals and camera height as declared |
| 5 | lighting | lit scene, final stills and frames | `render-studio-lighting` (method), walkthrough step 6-8 | windows not clipped; denoise holds |
| 6 | post | composited stills and shots | `render-box-vfx-shot-on-footage` for plates | client review notes closed |
| 7 | edit | the cut of the walkthrough | `render-studio-edit` | cut list equals the plan |
| 8 | grade-deliver | graded masters, every crop | `render-studio-grade-deliver` | every file decodes at its size |
| 9 | review | notes and approvals per version | `render-studio-review` when present, else this list | each note answered on a version |

Stills-only jobs skip 7. A day and night pair or a renovation is a branch at stage 3 or 5, never a second project.

## 1. CAD and brief intake (`intake`)
For: turn the drawings into data every later stage can test against. Takes: plans, sections, CAD or a room-size
list; the brief (audience, views, time of day). Makes: the rooms file, the view list, the assumptions list.
Ops: `svg.render` to draw the traced plan back; `measure.visual` of the drawn-back plan against the supplied plan.
Settings: metres throughout; every assumed dimension written down. Check: the drawn-back plan overlays the source;
no room without two dimensions. World holds: the rooms file, view list, source plan in assets. Fails: tracing by eye
with no overlay; a missing overall dimension guessed silently. Hosted: code first (dimensions must be true).
Ask the index: how do I trace a plan image into walls and openings? Sources: SOURCES.md, stage 1.

## 2. Modelling (`modelling`)
For: the building at real scale. Takes: the rooms file. Makes: walls, slabs, openings, context massing.
Ops: `procgen.room` for parametric rooms, `cad.build` for exact joinery, `blender.preview` clay views, `blender.check`
for the scene's facts. Settings: doors 2.0 to 2.1 m, ceilings 2.4 to 3.0 m, counters 0.9 m. Check: every room's size
equals the rooms file within 2 cm (`blender.check` facts against the file). World holds: the shell script and the
rooms file. Fails: correcting the mesh by hand instead of the rooms file; cutting windows after furnishing.
Hosted: code first. Ask: can a parametric room carry my door and window list? Sources: SOURCES.md, stage 2.

## 3. Materials and furnishing (`materials`)
For: surfaces and furniture that read as the specification. Takes: the shell, the material schedule. Makes: shaded
scene, furniture at real sizes. Ops: `material.synth`, `blender.preview` at 16 samples one still per room.
Settings: tiling in metres (boards 0.12 to 0.2 m wide, tiles at real size); dress only what cameras see. Check: no
visible repeat at the room's widest still; a chair seat near 0.45 m. World holds: material and dressing scripts.
Fails: 8K textures chased for realism; furniture placed before the view is decided (lock cameras first if the
brief names fixed views: then run 4 before 3). Hosted: mixed - a generator may draft a mood board; the schedule is
code. Ask: which tileable material fits oak floorboards? Sources: SOURCES.md, stage 3.

## 4. Cameras and paths (`cameras`)
For: the views and the path the client approves. Takes: the shaded or clay scene, the view list. Makes: still
cameras, the route with seconds per leg. Ops: `blender.preview` every 24th frame in clay; `image.perspective` on
each still to read the horizon and verticals. Settings: eye height 1.5 to 1.65 m; interiors start at 16 to 20 mm and
go no wider than needed; lens shift, never tilt; at most 1 m a second, eased starts and stops. Check: verticals
within 0.5 degrees; no wall crossed by the route. World holds: the cameras file. Detail: `cameras.md`.
Hosted: code first. Ask: how do I keep verticals straight in an interior still? Sources: SOURCES.md, stage 4.

## 5. Lighting and render (`lighting`)
For: the briefed hour and a believable exposure. Takes: cameras, scene. Makes: final stills and frames.
Ops: `blender.preview` while judging, `blender.render` for finals, `measure.grade` for clipping and levels.
Settings: sun from the building's orientation and the hour; area lights at windows; blackbody practicals; AgX view.
Check: windows clipped over no more than 2 percent of the frame; levels 0 to 100 on the waveform; a 256-sample frame
against 1024 samples with `measure.visual` holds min_ssim 0.95. World holds: the light script. Fails: a dark mood
render for a client who expects a bright room. Hosted: code first for the lit frames. Ask: where should the sun patch
fall at 10 am for a south window? Sources: SOURCES.md, stage 5.

## 6. Post and compositing (`post`)
For: what the render did not carry - the view outside, people for scale, the final still crops.
Takes: renders. Makes: composited stills and shots. Ops: `image.edit` for crops and overlays, `video.grade` for a
fixed look, `image.print_export` for print stills. Check: every still keeps its verticals (`image.perspective`
again); crops at the asked ratios. Hosted: generator first for entourage and the view outside, judged by the same
checks; never for the building itself. Ask: how do I set a site photograph behind the windows? Sources: stage 6.

## 7. Edit and conform (`edit`)
Point: `render-studio-edit`. Archviz change: one leg per room, about 6 seconds a move; hold on the hero view.
Ops: `media.concat` or `video.transition`; `measure.cuts` against the leg list. Check: cuts equal the leg list.

## 8. Grade, master and deliver (`grade-deliver`)
Point: `render-studio-grade-deliver`. Archviz change: stills at 3840x2160 or 3000x2000; the walkthrough at
1920x1080, 24 or 30 fps; a 1080x1920 cut when it sells on social feeds. Ops: `video.grade`, `media.transcode`,
`media.verify`, `media.probe`. Check: every deliverable decodes at its planned size and length.

## 9. Review and dailies (`review`)
For: notes against versions, never against memory. Takes: each version's stills and frames. Ops: `measure.visual`
against the parent version, `media.evidence` to read a delivered film's frames. Check: every note names a version
and is answered by a later one. The client's yes on the views (stage 4) and the finals (stage 8) are the two gates
a person signs.

## Order of rounds when unsure

Clay shell and one still camera, then the route in clay, then boxes for furniture, then materials, then daylight,
then practicals and a night branch, then small props, the view outside, people, depth of field, sound and titles.

## Where to read more

The rooms build, sub-kinds and the style table: `render-box-architecture-and-interior-walkthrough`. Light ratios as a
method: `render-studio-lighting`. Practitioner sources are still being read for stages 3, 6 and 9: SOURCES.md
marks each stage that has none yet.
