# Looks in Blender: an example and the routes `looks.py` does not cover

The helpers are in [`looks.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/skills/render-box-blender/looks.py),
which runs inside Blender; SKILL.md says which engine each needs.

A worked example is in the first lines of `recipes.py`.

- `face_shadow_material(name, shadow_map, light, shadow)` and `drive_face_shadow(controls, head, light)`: an anime face lit by
  image.shadow_threshold's map, its step set from the head and light each frame (`face_shadow_step` is the plain maths).
- `project_painting(camera, painting, objects)`: camera projection of a matte painting onto simple geometry.

Routes the helpers do not cover, each a few lines of your own script:

- Lit toon in Cycles (real cast shadows): a Toon BSDF (`ShaderNodeBsdfToon`, `component = "DIFFUSE"`, Size 0.5 to
  0.7, Smooth 0 to 0.05), one sun at strength 3 to 5 with `angle` near 0, a flat world colour for the shadow tone.
  Render at 64 to 128 samples with `denoise`. Tones follow the light, so set colours by a test frame.
- Freestyle lines, either engine (EEVEE on a GPU machine only): `scene.render.use_freestyle = True`,
  `scene.render.line_thickness = 2.5`, and on the line set `select_silhouette`, `select_border`, `select_crease`.
  It is slow on dense meshes.
- Light Path tricks (a colour only the camera sees, a switch on glossy rays) are Cycles only: EEVEE, on a GPU
  machine, answers only part of the Light Path node.
- PS1 frame: `resolution_x: 320, resolution_y: 240`, flat shading (`polygon.use_smooth = False` on every face),
  textures on `interpolation = "Closest"`, then scale up without smoothing in `ffmpeg.run` (`scale=...:flags=neighbor`).
  In EEVEE on a GPU machine also `scene.render.filter_size = 0.01` and `scene.eevee.use_shadows = False`.
- Holds on twos for a cel or stop-motion feel: the `stepped_animation` extension above, or set each keyframe's
  `interpolation = "CONSTANT"`.
- EEVEE has no Bloom setting in 5.3: add a Glare node set to Bloom in the compositor.
- Clean tone lines on a face: a Data Transfer modifier after the Armature, copying custom normals
  (`data_types_loops = {"CUSTOM_NORMAL"}`) from a smooth proxy head. Both engines.
- Distance fog for the PS1 look: enable the Mist pass (`view_layer.use_pass_mist`, world `mist_settings.start` 5 and
  `depth` 20 to 40) and mix the fog colour over the frame in the compositor. Both engines (EEVEE on a GPU machine).

## The PS1 warp, paper, clay, dispersion and caustics

Their names come from the documented Python API and were not re-read in the 5.3 source; none has been rendered.

| Helper | What it builds | Engine |
| --- | --- | --- |
| `looks.affine_uv(obj, uv_map, attribute)` then `looks.affine_vector(tree, attribute)` | The PS1 texture warp: a Geometry Nodes modifier stores UV times depth on face corners, and the material divides it back, so the texture slides in straight screen lines. Plug the returned socket into the Image Texture's Vector; triangulate first; add after `retro_snap` | Both the same |
| `looks.paper_material(name, colour, fibre)` | Cut paper or card: matt, with long fine fibres in the normal. Add a Solidify modifier for thickness | Both the same |
| `looks.clay_material(name, colour, dents, prints)` | Modelling clay: broad thumb dents under a fine grain. Hold the keys on twos (`stepped_animation`) for stop motion | Both the same |
| `looks.dispersion_glass(name, ior, spread)` | Glass that splits colour: red, green and blue Glass BSDFs stepped in index of refraction | Cycles only |
| `looks.caustics(scene, caster, receiver, light)` | Shadow caustics: the light pattern a glass or liquid object throws on a receiver, from a Sun, Point or Spot light | Cycles only |
