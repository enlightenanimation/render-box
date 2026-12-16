---
name: render-studio-lighting
description: Light each shot on grey clay with a measured three-layer kit (key, fill, practicals) in kelvin, then prove key-to-fill ratio, levels, clipping and colour against the colour script by numbers before anchors or shots are made. Load it after previs and assets pass, for every in-engine shot and every shot whose anchors are restyled from previs.
---

# Lighting: a light-only pass on clay

**Stage 11, id `lighting-<shot>`.** From `render-studio-assets-matte` (assets linked into previs); hands to
`render-studio-anchors`.

Light is fixed once, on clay, before any look is painted over it. The anchors restyle lit clay, route A renders it,
and route E lays it over plates, so every route inherits the same direction, colour and contrast. Vision models
judge light and colour poorly, so this stage measures: ratios from solo-light renders, levels from scene-linear
EXR, clipping and colour from display frames. Read `render-box-blender` for the calls.

**Owner rule: frames are film, not slides.** No cards, panels, bullet lists, captions-as-content or web-page chrome
on a frame. Picture and sound carry the story; light is one of the carriers (a lamp dimming, a colour shifting) and
must be motivated by something in the world, never a graphic glow laid over the picture.

**The studio kit** (`picture`, `sheets <kind>`) is the `render/studio/` package: send it as call inputs
(`kit.kit_inputs()`) to `sandbox.run {runtime: "python", entry: "studio_main.py", argv: [<command>, "spec.json"]}`.
`picture` reads `studio.picture_in.v1` (`video`, `fps`, `shots`, `colour_script`, `light`, `seams`, `pose`) and
runs every check whose input is given. Every `light.*` id resolves to the shipped
[light_checks.py](light_checks.py) (numpy and Pillow). Files importing `bpy` are GPL-3.0-or-later and never live in
this repository (ours are in render-box-blender), so `light_<scene>.py` and `measure_light.py` stay yours.

## Inputs

- `previs/previs.blend` with assets linked in; `shots/<id>.json` (`light_kit.kit`, `light_kit.key_to_fill`,
  `colour_target`, `holds`, `handles_frames`); `animatic/cuts.json` for frame in and out.
- `look/colour_script.json`: each scene's tokens and `light` bands, each shot's luma and hue targets.
- For a light driven by the music (a hue that follows pitch): the MIDI and pitch-to-hue curve locked at the animatic.

## Artefacts

| File | What |
|---|---|
| `lighting/light_<scene>.py` | Your script applied to the previs scene: lights, colours, render settings |
| `lighting/lit.blend` | The lit clay scene |
| `lighting/lighting.json` | Measurement plan ([template](lighting.template.json)), bands copied from [light_kits.json](light_kits.json) |
| `lighting/measure_light.py`, `lighting/report.json` | Your Blender measuring dump (step 3); the envelope from `light_checks.py` |
| `lighting/png/<shot>_f<frame>.png` | All-lights display frames, 480x270, the colour checks' input |
| `lighting/ref/<shot>_first.png`, `<shot>_last.png` | Lit reference frames, 1920x1080, at clip in and clip out (step 6); anchors read them |
| `lighting/colour_report.json`, `lighting/scopes_<shot>.png` | Kit colour-target report and scope sheet |

## The kit

Three layers, named so the script can solo them: `LGT_key_*` (one per shot, motivated by a visible or implied
source), `LGT_fill_*` (bounce or sky, cooler), `LGT_prac_*` (accents and flashes), plus optional `LGT_rim_*`. A
practical lamp is two things: an emissive shade mesh in frame (glow only) and a hidden `LGT_key_` light inside it
that does the real lighting. Starting values per kit are in `light_kits.json`; for a night interior: key 2400-2800 K,
radius 5-15 cm, 1-2 m from the subject; fill 6500-9000 K at 2-5% of the key's power; ratio 6:1 to 10:1, or 4:1 to
6:1 when a face must read; shade emission 8-20; key side 0.25-0.45 and shadow side 0.03-0.06 scene-linear on clay of
albedo 0.40; display mean 0.12-0.22 with the 1st percentile at least 0.01.

## The loop

1. **Pick the kit** named by the card's `light_kit.kit` in `light_kits.json`; copy its bands into `lighting.json`,
   narrowing `ratio_band` to the scene's `light.key_to_fill` in the colour script; the card's `light_kit.key_to_fill`
   must lie inside it. Choose 3 probe frames per shot (first, middle, last, avoiding flash frames).
2. **Light** in `light_<scene>.py`: colour from kelvin through a Blackbody node in each light's node tree
   (`light.use_nodes = True`), never by eye; Cycles CPU, view transform AgX, look None, one exposure per sequence;
   adaptive threshold 0.02 for drafts and 0.01 for finals, min samples 24, max 128 to 256 with OpenImageDenoise,
   indirect clamp 8, diffuse bounces 3 to 4. Light linking (a rim on the character only) needs checking on the
   installed Blender before you rely on it.
3. **Measure.** `sandbox.run {runtime: bash, entry: run_light.sh, argv: []}`, inputs [run_light.sh](run_light.sh),
   `lit.blend`, `lighting.json`, `measure_light.py` and `light_checks.py` (at most 10 shots a call). Your script
   renders key alone, fill alone, all lights at 16 and 64 samples (480x270), masks the subject with rays from the
   camera (`scene.ray_cast` on a 160x90 grid; 480x270 renders pooled 3x3 onto it) and writes `out/light_dump.json`
   and the PNGs (format in `light_checks.py`'s docstring); the shipped checks write `out/report.json`. Solo a layer by `hide_render` on the other lights and zero the shades' emission (never hide a
   shade: it shapes the lamp's light). Read EXR pixels with `bpy.data.images.load` as Non-Color, rows bottom-up.
4. **Check colour** with the kit: `sandbox.run {runtime: python, entry: studio_main.py, argv: ["picture",
   "spec.json"]}` with `video` (the all-lights frames encoded at the film's fps), `shots` and `colour_script`:
   `colour_luma_p2:<shot>`, `colour_luma_p98:<shot>`, `colour_hue:<shot>` against the card's `colour_target` (per
   shot, never global limits); for a music-driven light add `light` (`{from_frame, to_frame, box, score, curve}`)
   for `hue_follow` against the locked MIDI. Then `["sheets", "scopes", "spec.json"]` per shot.
5. **Adjust one light at a time** and remeasure. The ratio moves with fill power (halve it, the ratio doubles); key
   level moves with key power or distance (twice the distance is a quarter of the light). Never fix a shot with
   exposure: exposure is per sequence, so changing it for one shot breaks the cut.
6. **Render the reference frames** for anchors and the vote: `blender.render {blend: lit.blend, frame_start,
   frame_end, samples: 128, denoise: true, format: PNG, resolution_x: 1920, resolution_y: 1080}`, one call whose
   items are each shot's clip in (frame in minus `handles_frames`) and clip out (frame out plus `handles_frames`),
   saved as `lighting/ref/<shot>_first.png` and `_last.png`.

## The gate

Numbers first, all blockers, per probe frame: `light.key_fill` (ratio in band), `light.key_level`,
`light.shadow_level`, `light.practical_emission`, `light.blown` (at most 0.1% of the frame at display 254 or above
outside an 8 px halo around practicals), `light.display_mean`, `light.black_floor` (unless the card declares crushed
blacks), `light.noise_bias` (16 against 64 samples within 0.01 mean luma), then the kit's `colour_*:<shot>` and, where
used, `hue_follow` checks. Then 3 voters from 3 model families see the lit first and last frames beside the board, the
scope sheet and the colour-script strip, and score: the light has a source the audience can place; the subject
separates from the background; mood matches the colour-script strip; direction agrees across the scene's shots.
Voters are never asked for a ratio or a colour value: the report has those. Pass is 2 of 3 with every criterion at 4
or more. On fail, two retries with the fix note, then a bounce to the shot card (an impossible kit) or to look
development (a colour script that contradicts itself).

## Rules

- **Tone-map once.** Cycles output passes through AgX once. Generated video arrives display-referred: never push it
  through AgX again and never "linearise" it; the grade matches everything in display space with one CDL or LUT.
- **Per-shot targets, not global limits.** A power-cut night with crushed blacks or a bright amber lamp is right
  when its card says so; a global "no pixel under 16" rule would fail the film's best shots.
- **One motivated key per shot.** Two keys give two shadows the audience cannot explain.
- **Avoid volumes on CPU.** A beam of light in a volume costs minutes a frame; use a low-density volume only inside
  the beam's box, or none.

## Worked example (storm front, shot S08, the keeper in the lamp room)

Card: route A, MCU, 50 mm, `light_kit.kit` `storm_dusk`, key the lamp beam at 3200 K from frame right, fill the
storm sky at 7500 K, `key_to_fill` 6; scene SC2's band 6:1 to 10:1. First measurement at frame 1105: key alone 0.30
on the subject, sky fill (world) 0.11, ratio 2.7: too flat, `light.key_fill` failed. World strength 0.30 to 0.12 cut
the fill to 0.044: ratio 6.8. Then key side 0.36, shadow side 0.05, desk-lamp shade emission 12, blown share
0.0004, display mean 0.17, 1st percentile 0.013, noise bias 0.006. Colour target `S08` in the colour script: hue
median 212 degrees against 200-225, luma p98 0.81 against 0.74-0.85: pass. Votes 4/4/4/5, 5/4/4/4, 4/3/4/4: passed
2 of 3. Route A has no handles, so the reference frames are 1105 and 1200.

## Do not

- Light a shot you render yourself with `video.relight` (hosted Render Box only): change its lamps. It adds one light to
  a plate or a generated clip from estimated depth, casts no shadow and keeps the light already there.
- Judge exposure or colour from a picture: compute it.
- Light with EEVEE or Workbench: they do not render on this service.
- Change materials here: clay stays 0.40 grey so the numbers compare across shots.
- Add a light only to make a frame prettier when nothing in the world could cast it.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Pick the kit on the shot branch** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_branch {world_id, name}` named `lighting-<id>`, then `world_change {world_id, write, if_version}` with `lighting.json` · check: the kit named by the card's light kit is copied with its bands · search: "light kit", "lighting"
2. **Light in a script** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: colour from kelvin; one light per change · search: "blackbody", "key fill ratio"
3. **Measure** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: key-to-fill ratio and exposure inside the kit's bands · search: "light measure", "exposure"
4. **Two light states as branches** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_branch {world_id, name}` per alternative, one light changed · check: both pass the measure before any look · search: "light alternative", "mood light"
5. **Render the reference frames** · ops `blender.render`, `video.relight` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the first frame written as `lighting/ref/<id>_first.png` · search: "reference frame", "clay light"
6. **Merge and gate** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_merge {world_id, theirs, if_head}` per shot's lighting branch into trunk in film order, then `world_change {world_id, write, if_version}` writes the gate files · check: the vote passes; `lighting/lit.blend` rebuilt from the merged scripts · search: "lighting gate", "merge lighting"
### Assemble by merge
Each shot's light script is built on `lighting-<id>` and merged in film order; scene-wide lights are trunk's. `lighting/lit.blend` never merges: rebuild it from the merged light scripts (`recompute`). Clash rule: a shared scene light changed by two shots is trunk's decision: `escalate`.
### Branch to compare
Two light states are sibling branches; render the reference frame of each with one op and params; `world_render_diff`; the vote picks; `world_promote`.
