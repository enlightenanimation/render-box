<!-- written by docs/index/build_pipelines.py from pipelines.jsonl; do not edit -->
# render-studio-lighting in every production kind

`render-studio-lighting` serves these stages of the pipelines in `docs/pipelines/`. Where a kind differs from the 3D film its SKILL.md describes, follow the row: what that stage makes, with which operations, and the gate that ends it.

| Pipeline | Stage | What it makes there | Operations | Gate |
|---|---|---|---|---|
| `docs/pipelines/animated-3d-film.md` | Effects, lighting and render | Add simulated effects, light each sequence and render the shot passes. Out: render passes (EXR). | `blender.render`, `cloth.sim`, `particles.cpu` | lighting dailies: key shots approved per sequence before the rest render |
| `docs/pipelines/vfx-shot.md` | Lighting and render | Light CG elements to the plate's light and render passes. Out: lit element renders and passes. | `blender.render`, `real2sim.fit_light` | element levels within 2 per cent of the plate's |
| `docs/pipelines/game-cinematics.md` | Lighting masters | Light each location once, approve it on its key shots, and light every shot from its master. Out: a lighting master per location and time of day. | `blender.preview`, `measure.grade`, `web.capture` | each master approved on its key shots |
| `docs/pipelines/archviz.md` | Lighting and render | Light by sun position and time of day and render. Out: renders. | `blender.render` | exposure within range; no fireflies (measure.visual) |
| `docs/pipelines/product-viz.md` | Lighting | Light for the product's form and finish. Out: lit scene. | `blender.preview` | highlights describe the form; label legible |
