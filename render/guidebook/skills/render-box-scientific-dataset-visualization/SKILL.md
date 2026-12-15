---
name: render-box-scientific-dataset-visualization
description: Show a real dataset truthfully - a field, volume, point cloud or time series mapped to colour, shape and motion on one fixed scale with a legend and units - as a figure, a journal-cover still or a short film whose values can be read back from its frames. Use it for "animate this temperature field over a year", "a volume render of this CT stack", "streamlines of my flow simulation", "a cover image from our microscopy data". Not for a narrated story built on charts, a physics experiment explained, or a simulation made for spectacle.
---

# Scientific dataset visualization

A real dataset shown truthfully as a figure, still or short film: a field, volume, point cloud or time series mapped to colour, shape and motion with a fixed scale, a legend and units, its values read back from the frames. Send a narrated story told with charts and archive to `render-box-data-and-documentary-story`, a lesson built on one simulated experiment to `render-box-physics-experiment-explainer`, physics made for its own spectacle to `render-box-simulation-study`, and a static diagram of a process to `render-box-infographic-and-diagram`.

## What done looks like

- One still at 3000x3000 or 3840x2160 PNG, or a film of 10 to 40 seconds at 1920x1080, 24 or 30 fps, H.264.
- One colour scale fixed for the whole piece (never re-scaled per frame), perceptually uniform (viridis, cividis, magma) unless the field has a natural zero, then diverging.
- A legend with units and the value range; a time stamp on every frame of a film.
- A sampled value read back from a frame within 2 percent of the data at that point.
- The data source, its date and any resampling stated in a caption or end card.

## Define the look first

1. **The question the picture answers:** one sentence; it decides what is mapped to colour and what to shape.
2. **The dataset:** format, grid, units, missing values; `data.read` turns a NetCDF, HDF5, DICOM or GeoTIFF file into plain arrays with its units, dimensions and spacing; state every resampling after it.
3. **The mapping:** variable to colour (scale, range, clip), to height or opacity, to motion; one variable per channel.
4. **The view:** 2D map, 3D surface, volume, points or streamlines; camera and time span.
5. **The style:** Photoreal 3D or Glass for covers; Flat vector or Motion graphics for figures; Shader and generative for dense fields.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked: goal: a 10-second film of a 2D field evolving, readable at phone size · look: one fixed colour scale with a legend and units; a time stamp on every frame; no rescaling between frames · fixed: the dataset as supplied · checks: `media.probe`: size and frame count as briefed; `measure.visual` first frame against last: changed, min_changed 0.05; a value read back from frame 1 at a named point within 2 percent of the data · judge at: frames 1, 120 and 240 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-scientific-dataset-visualization`; the style file; `render-box-vision-measure` (for `measure.visual`); `render-box-join-subtitles-package` (for `media.probe`); `render-box-blender` (for `blender.render`) when the view is 3D. Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with scientific dataset visualization"}`; `docs_list {q: "what number passes for scientific dataset visualization"}`; `docs_list {q: "what should I do first on scientific dataset visualization"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/take.py` (reads the arrays, maps and draws) · `data/` (the arrays or a fetch script, never large binaries). Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `sandbox.run {runtime: "python", entry: "src/take.py"}` for 2D views; `blender.render {script: "src/scene.py"}` for 3D views. To change a take, edit the source and save a new version, never new arguments.
**Sources.** `world.render.json` · `src/look.md` · `src/take.py` (reads `arrays.npz` and `data.json` from `data.read`, maps and draws) · `data/` (the dataset file or a note of where it came from and its licence). Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `data.read {data: "field.nc"}` once a dataset version, then `sandbox.run {runtime: "python", entry: "src/take.py"}` for 2D views; `blender.render {script: "src/scene.py"}` for 3D views. To change a take, edit the source and save a new version, never new arguments.
**Judge.** `media.probe` gives the briefed size and count; `measure.visual` of frame 1 against the last frame, expect changed, min_changed 0.05 (0.01 in a line look such as vector display, plotter or line art, whose marks cover a few per cent of the frame); a change fail means too little of the frame moves: grow the series from zero or step the time axis across the frame, and keep fields and titles off the data; the readback script samples the named point and inverts the colour scale: within 2 percent. Then look. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 the field as a flat colour map with legend, check: readback within 2 percent · 2 time steps on the fixed scale, check: the scale never moves · 3 annotations and units (lookup), check: labels legible at 540 px · 4 3D form or volume when asked (lookup), check: the colour of a sampled point still matches · 5 camera move and final samples, check: first against last frame changed. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: a real dataset shown truthfully. Not for a generator.

## Steps

1. **Read.** `data.read {data, variables?, stride?}` writes `out/arrays.npz` and `out/data.json`; copy each variable's shape, dims, units, min, max and NaN share into `src/look.md`, and for DICOM the spacing and window.
2. **Fix the scale.** Choose the colour map and range once from the whole dataset; save it as `src/scale.json`. In `sandbox.run` (runtime python) `import cmasher` gives perceptually uniform maps as `cmr.<name>` (sequential `cmr.ember`, `cmr.rainforest`; diverging `cmr.iceburn` around a meaningful zero); check the map's lightness rises from one end to the other before the first frame, and never use a rainbow map for a value. colorspacious 1.1.2, CMasher's one dependency, is installed beside it.
3. **Draw one frame.** A flat map with legend and units; read back three values.
4. **Time.** All frames on the same scale; interpolate between samples only when said so on screen.
5. **Form.** For 3D: heights or isosurfaces as a mesh, volumes as density, points as instanced spheres, rendered with `blender.render`; streamlines with `image.streamlines`.
6. **Words.** Title, units, source and date; `typst.compile` for a caption card.
7. **Deliver.** `ffmpeg.run`, then `media.verify` and `media.probe`.

A worked source-only world for the smallest version is in `examples/common/grid/scientific-dataset-visualization/`.

## Reading the file

- **One reader.** `data.read` finds the format from the first bytes: NetCDF classic (SciPy), NetCDF-4 and HDF5 (h5py), DICOM (a `.dcm` or a `.zip` of slices) and GeoTIFF. Read once per dataset version and draw only from `arrays.npz`; `data.json` carries the units and the steps applied.
- **CF packing is undone for you.** `_FillValue` and `missing_value` are NaN, the valid range is applied, then `scale_factor` and `add_offset`; draw NaN as its own grey in the legend, never as the lowest colour.
- **Big files.** Name `variables` (HDF5 paths without the leading slash) and raise `stride` instead of reading everything; at most 268 million values a call. CDF-5 NetCDF is refused: rewrite it as NetCDF-4 first.
- **DICOM.** The largest series in a zip becomes the volume (z, y, x), ordered by position along the slice normal, in Hounsfield units for CT; `geometry.spacing_mm` sets the voxel size in the scene (a volume drawn with square voxels on a 0.5 by 0.5 by 2.5 mm series is squashed five times). Use the stored window (centre, width) as the colour range unless the brief says otherwise; MONOCHROME1 inverts the colour scale, not the numbers. JPEG-compressed series are refused: convert to explicit VR little endian before the call.
- **Check.** A value read back from the drawn frame against `arrays.npz` at the same index, within 2 percent; the legend's units equal `data.json`'s.

## Add complexity in this order

1. A flat colour map with a legend.
2. Time steps on one scale.
3. Annotations and a source line.
4. A 3D surface or volume.
5. A camera move.
6. Several variables side by side.

## Sub-kinds

- **Journal cover still:** one 3D frame, high samples, no legend on the art, a legend in the caption.
- **Figure film:** a flat map over time with a legend and time stamp.
- **Volume flythrough:** CT, MRI or simulation volume with transfer-function opacity.
- **Flow:** streamlines or particles advected through a vector field.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Photoreal 3D (`photoreal-3d`) | core | True materials and light, as if photographed; the data on one fixed colour scale with units. | nothing |
| Flat vector (`flat-vector`) | core | Flat shapes, exact labels; the data on one fixed colour scale with units. | nothing |
| Motion graphics (`motion-graphics`) | core | Labels, arrows and values that build; the data on one fixed colour scale with units. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | core | Glass and gloss surfaces; the data on one fixed colour scale with units. | nothing |
| Shader and generative (`shader-and-generative`) | core | One shader that draws the whole frame; the data on one fixed colour scale with units. | nothing |
| Stylized 3D (`stylized-3d`) | works | Simplified forms and a planned palette; the data on one fixed colour scale with units. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Faceted or voxel forms; the data on one fixed colour scale with units. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | works | An orthographic miniature on a base; the data on one fixed colour scale with units. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | A quick drawn line that boils; the data on one fixed colour scale with units. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | works | Ink contours with hatching from tone; the data on one fixed colour scale with units. | nothing |
| Kinetic typography (`kinetic-typography`) | works | Words carry the piece; the data on one fixed colour scale with units. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | works | Pure form and motion; the data on one fixed colour scale with units. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | Two tones and a dot pattern; the data on one fixed colour scale with units. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | works | Single-stroke lines a plotter could draw; the data on one fixed colour scale with units. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | works | Two or three colours and hard shadow; the data on one fixed colour scale with units. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | works | A scanned real place or object; the data on one fixed colour scale with units. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Panelled hard-surface forms; the data on one fixed colour scale with units. | nothing |
| Toon and cel (`toon-and-cel`) | rare | Flat tones with drawn outlines; the data on one fixed colour scale with units. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Painted surfaces over the true forms; the data on one fixed colour scale with units. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | rare | Soft washes over a clay render; the data on one fixed colour scale with units. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | rare | Card or clay pieces on held frames; the data on one fixed colour scale with units. | nothing |
| Pixel art (`pixel-art`) | rare | A small grid and a fixed palette; the data on one fixed colour scale with units. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | A broken screen signal; the data on one fixed colour scale with units. | nothing |
| Analog film and archive (`analog-film-and-archive`) | rare | A film or archive print; the data on one fixed colour scale with units. | nothing |
| Footage with VFX (`footage-with-vfx`) | rare | Rendered elements set into filmed plates; the data on one fixed colour scale with units. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | rare | A broadcast tape look; the data on one fixed colour scale with units. | nothing |

No fit: Anime, 2D cut-out and rigged puppet.

## Sound

Usually silent; a soft bed when shown publicly. No sonification unless asked.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Readback | a sampled value from a frame against the data | within 2 percent |
| Scale | the colour range across frames | identical in every frame |
| Change | `measure.visual` first against last | changed, min_changed 0.05 (0.01 in a line look such as vector display, plotter or line art, whose marks cover a few per cent of the frame) |
| Files | `media.verify`, `media.probe` | size and length as planned |
| Read | `data.json` | units present for every drawn variable; NaN share stated on screen when above 0.01 |

## Quick scientific stills (PyVista)

For a still or a turntable of a mesh, volume or VTK file without a Blender scene, a `sandbox.run` bash entry reaches `/opt/tools/sci/bin/python` with PyVista 0.49.3 on VTK 9.7.2 (MIT, BSD-3-Clause). Set `pv.OFF_SCREEN = True`, make `pv.Plotter(off_screen=True, window_size=(1920, 1080))`, add the mesh with its named scalars and a fixed `clim`, and write `plotter.screenshot("out/still.png")`; `plotter.open_movie` with `orbit_on_path` gives a turntable. `pv.read`
reads `.vtk`, `.vtu`, `.vtp`, `.stl` and `.ply`. Check that `actor.mapper.scalar_range` equals the `clim` you meant
(the scalar bar shows that range) and that the frame is not blank. Pick Blender for lit, art-directed frames.

## Not available yet



- A transfer-function editor for volumes; write it in the scene script.

## A solver's mesh sequence (blender.render, extensions ["sequence_loader"])

When another program wrote the simulation (one `.obj`, `.ply`, `.vtk`, `.vtu` or `.bgeo` file a frame), upload the
files under one folder and render them with the `sequence_loader` extension instead of rebuilding the motion: set
`scene.BSEQ.use_relative = False`, `use_pattern = True`, `path` to the folder's absolute path and `pattern` to the
file pattern (`frame_####.obj`), then call `bpy.ops.sequence.load()`. The extension swaps the mesh at every frame
change, so give it a material and lights as any object. Check: the frame count of the film equals the file count,
and the object's bounds at the first and last frame equal those of the first and last file. Pitfalls: a relative path
cancels the load in an unsaved scene; a gap in the numbering repeats the previous mesh. For a liquid Blender bakes
itself, use `liquid` instead.

## Volumes and isosurfaces with VTK (sandbox.run, then blender.render)

The CPU image's `sandbox.run` Python carries VTK 9.7.2 (Kitware, BSD-3-Clause). Use it to read `.vtk`, `.vti`, `.vtu`, NetCDF, DICOM series and Exodus files, and to turn a volume into a mesh: `vtkFlyingEdges3D` for an isosurface at a stated value, `vtkStreamTracer` for streamlines through a vector field, `vtkWindowedSincPolyDataFilter` to smooth without shrinking. Import only data and filter modules (`vtkmodules.vtkIOXML`, `vtkmodules.vtkIONetCDF`, `vtkmodules.vtkFiltersCore`, `vtkmodules.vtkFiltersFlowPaths`); the image has no display, so never open a VTK render window. Write the mesh with `vtkPLYWriter` into `src/`, save `src/iso.json` with the value, units and the surface area from `vtkMassProperties`, and draw it with `blender.render` under the dataset's colour scale.

Check before rendering: the area and the enclosed volume are finite and non-zero, and a known shape in the data (a sphere of radius r has area 4πr², within 2 percent at 48³) gives its expected area. Best for: medical and simulation volumes, isosurfaces, streamlines and unstructured meshes turned into a picture. Not for: a flat map (draw it in `sandbox.run` with the scale), a solver's own mesh sequence already on disk (Sequence Loader above), or point clouds (instanced spheres in Blender).
