---
name: anime
title: Anime
description: The look of Japanese television and film animation: flat two-tone characters with thin tinted lines, held poses, painted backgrounds and a glow added in compositing.
aliases: anime style, japanese animation, anime look, sakuga, impact frames, limited animation, anime shading, manga style animation, vtuber style, 2d anime from 3d, anime opening, 二次元, 动漫风格, 日式动画
not: Plain two-tone shading without anime timing or painted backgrounds belongs to Toon and cel; a rigged flat puppet belongs to 2D cut-out and rigged puppet.
---

# Anime

The look of Japanese television and film animation, made here from 3D or from code. Flat two-tone characters with drawn lines move in held poses over painted backgrounds, and light is added afterwards in compositing. It differs from Toon and cel (see the Toon and cel style (`docs/styles/toon-and-cel.md`) for the shared shading routes) in four things: designed face shadows, limited animation, painted backgrounds, and the compositing pass.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Chibi and super-deformed.** tiny, cute versions of characters: giant heads, stub limbs, almost no shading. Differs by: Height 2 to 3 heads; head 40 to 50 percent of total height; Eyes large and low on the face; no nose; mouth a small line; One flat tone per material with an optional single shadow shape under the chin; Motion bouncy and on twos; squash up to 15 percent; Outline 3 px for sticker-like read. Cycles (works today): anime default route with flat emission colours; orthographic sheet via `image.sheet`. EEVEE (GPU machines, being built): flat emission renders the same in both engines. Tell it apart by: Head height over total height above 0.38; At most two tones per material; Outline at least 3 px.
- **Fighting-game 2D-look 3D.** 3D characters posed and lit so every frame reads as a drawing: no in-between interpolation, normals edited by hand, lighting set per character. Differs by: No interpolation: every pose is a key held 2 to 4 frames (constant interpolation); Custom normals edited or transferred so shade shapes are designed, not computed; Each character has its own light vector, re-aimed per shot; Per-pose scale and stretch on limbs and swapped hands or faces for strong poses; Inner lines live in the texture along UV-straightened seams. Cycles (works today): emission two-tone with a per-character light vector property; constant interpolation on all bones; `motion.retarget` then a hold pass; `blender.render`. EEVEE (GPU machines, being built): Shader to RGB with light linking so each character's Sun lights only that character. Tell it apart by: No frame shows an in-between: bone curves are constant between keys; Two tones per material with designed shadow shapes on the face; Lines keep one width under camera zoom.
- **Game-anime toon.** the polished look of current anime-style games: soft-edged shade bands, a face that never shows an ugly shadow, and a thin bright rim. Differs by: Shade bands from a ramp texture per material (skin, hair, cloth), band edge softness 2 to 5 percent, not a hard step; Face shadow from a threshold map sampled by the angle between head forward and light, mirrored when the light crosses the nose; Rim: 2 to 4 px bright edge on the lit side, from normal against view, masked by the light side; Hair highlight as a soft band that slides with view height; Saturation high; shadows shift toward purple or teal, never grey. Cycles (works today): emission materials: light vector dot normal into the ramp texture's U; threshold map compared with the head-angle value; `blender.render` > `ffmpeg.run`. EEVEE (GPU machines, being built): same node logic, or Shader to RGB feeding the ramp so real lamps drive it; rim by a Fresnel-masked emission. Tell it apart by: Skin resolves to 2 or 3 soft bands, not a hard two-tone; No shadow shape crosses the eyes at any head angle; A rim pixel band is present on the lit silhouette side.
- **Impact frames and effects animation.** one to three shocking frames at a hit: inverted or monochrome drawings, radial lines, then a hold. Differs by: 1 to 3 frames, each shown once at 24 frames per second; Black and white or one accent colour, values inverted from the shot; Radial speed lines from the contact point; rough shapes for smoke and flash; No more than 3 flashes per second (photosensitivity); Followed by a held pose of 6 to 12 frames. Cycles (works today): render the hit frame, then `ffmpeg.run` negate and threshold, or draw lines in `glsl.render`; cut in with `ffmpeg.run`. Tell it apart by: Flash frames per second at most 3; Impact frames are two-valued or one accent; A hold of at least 6 frames follows.
- **Luminous painted-sky anime.** background-led frames: huge painted skies, glowing light, saturated gradients, small figures. Differs by: Sky fills 50 to 70 percent of the frame; Glow strong: screen a 30 to 60 px blur of highlights at 15 to 25 percent; Complementary gradient (blue to orange) in sky and shadows; Light shafts and a lens flare streak on the sun side; Characters, if any, rim-lit and under 25 percent of frame height. Cycles (works today): `matte.render` for the painted plate or `blender.render` of a 3D set with painted textures; glow and flare in `ffmpeg.run`. EEVEE (GPU machines, being built): volumetric shafts and glare are faster here; `eevee.use_volumetric_shadows` on. Tell it apart by: Sky area above half the frame; Mean saturation above the style default; Glow energy above 10 percent of highlight energy.
- **Model sheet and line art.** the studio reference sheet: the character in flat colour or line on guide lines. Differs by: Orthographic camera; front, three-quarter, side, back at equal scale; Flat fills or line only; white ground; no glow; Horizontal guide lines at head, shoulder, hip, knee, foot; Expression row and mouth chart; palette chips with values. Cycles (works today): flat emission and Freestyle; four `blender.render` stills; `image.sheet`. EEVEE (GPU machines, being built): identical result; use whichever is free. Tell it apart by: Heights across views agree within 1 percent; Background is one flat colour; At most one tone per material.
- **Nineties retro cel.** hand-painted cel animation as broadcast and taped in the 1990s: muted colour, soft lines, glow on highlights and a slightly unsteady picture. Differs by: Frame 4:3 (1440 x 1080 or 960 x 720); Palette lowered in saturation 15 to 25 percent; blacks lifted to 5 percent; Lines softened by a 0.6 to 1 px blur; colour bleed 1 px to the right; Halation: screen a 20 px blur of the highlights at 5 to 8 percent; Grain at 3 to 5 percent; gate weave under 1 px; animation on threes. Cycles (works today): anime default route, then `ffmpeg.run` with scale, blur-and-screen, noise and a small per-frame shift. EEVEE (GPU machines, being built): Diffuse into Shader to RGB into a constant ramp; lamp `shadow_soft_size` 0; `eevee.use_raytracing` off; glow by a compositor Glare node. The finishing pass is the same. Tell it apart by: Aspect ratio is 4:3; Highlight glow present: blurred highlight energy above 3 percent of the frame's; Pose changes at most every third frame.
- **Painterly pastoral anime.** soft hand-painted nature and gentle character shading, in the manner of classic theatrical anime. Differs by: Foliage as painted clumps: normals from a sphere so each clump shades as one mass, brush-textured alpha cards; Palette warm and mid-saturation; greens varied in hue; Lines thin (1 to 1.5 px) and brown, not black; Characters with one soft shadow tone and no rim; Backgrounds painted, with visible brush texture. Cycles (works today): foliage with transferred sphere normals and emission ramp; `matte.render` plates; `blender.render`. EEVEE (GPU machines, being built): Shader to RGB on foliage with a 3-step ramp; soft Sun (`shadow_soft_size` 0.02). Tell it apart by: Line colour is brown, not black; Foliage shades in 3 steps per clump; No rim light or glow band on characters.
- **VTuber avatar look.** the streaming-avatar look built on the VRM format: clean two-tone material, springy hair, expressive face keys. Differs by: Model arrives or leaves as VRM with humanoid bones; Material: two-tone with a lit and shade colour texture pair and outline width, as the format's toon material defines; Expression keys: five vowels, blink, four emotions; Spring bones on hair, ears, skirt; Framing: bust, front light, plain or room background. Cycles (works today): VRM import > emission two-tone rebuilt from the lit and shade colours > `face.from_audio` to vowel keys > `blender.render`. EEVEE (GPU machines, being built): the add-on's own toon material is built for EEVEE and should render directly. Tell it apart by: File validates as VRM with all required bones; Five vowel keys present and each changes the mouth; Hair chains move after a head turn.

## What makes it read

1. Character colour has exactly two tones per material (base and shadow), sometimes a third for a small highlight shape. No gradient across a tone.
2. The shadow colour is a hue shift, not a darker grey: shift hue 10 to 20 degrees toward blue or violet, raise saturation 10 to 20 percent, lower value 20 to 35 percent.
3. The face has a designed shadow: a clean curve under the chin and one side of the nose, never the speckle that real normals give. No shadow crosses the eyes.
4. Lines are thin (1.5 to 3 px at 1080p), dark but tinted (a darker version of the fill beside them, not pure black), slightly thicker on the silhouette than inside.
5. Eyes carry the detail: a dark upper lash line, a two-tone iris, one or two hard white highlight shapes that do not move with the light.
6. Characters hold poses. A pose stays for 2 or 3 frames at 24 frames per second; the camera and backgrounds move every frame.
7. Backgrounds are painted and softer than the characters: lower contrast lines or none, gradients, visible brushwork.
8. A compositing layer sits over everything: a soft glow on bright areas, a coloured light wash, sometimes dust or light rays.

## Define the look first

- Tones: two or three. Default: two plus an eye and hair highlight shape.
- Palette: base and shadow hex pair for skin, hair, each garment. Default: derive the shadow with the rule in point 2.
- Line: colour, width, silhouette boost. Default: 2 px inner, 3 px silhouette, colour 60 percent darker than the fill.
- Face shadow: edited normals, a shadow threshold map, or no face shadow. Default: edited normals (a smooth proxy sphere).
- Stepping: twos, threes, or mixed. Default: body on twos, fast actions on ones, camera on ones.
- Mouth: three shapes (closed, half, open) or five vowels. Default: three for television, five for avatars.
- Background: painted plate, 3D with paint filter, or gradient. Default: painted plate.
- Compositing: glow strength and wash colour. Default: glow at 15 percent, warm wash at 10 percent.
- Frame rate and shape: Default 24 frames per second, 16:9; 9:16 for social cuts.

## Build it

Default finish on every 3D route: `image.cel_ink` with the object-ID matte as `regions` (tones 2, line_px 2, silhouette 1.5, line_colour tint), then the painted plate behind it, glow and wash; it gives the two tones and the tinted lines when Freestyle draws nothing.

### Cycles route

`blender.render` and `blender.preview` draw with Cycles today (EEVEE for GPU machines is being built), so the common tutorial route (Diffuse into Shader to RGB into a ramp) is not available. Use these.
1. Two tones without a light. In each material compute the tone yourself: Geometry node Normal, Vector Math dot product with a light direction vector (a Value-driven Combine XYZ, the same in every material, so one script variable is the sun), Math greater-than a threshold (0.0 to 0.2), then Mix between the base and shadow colours into an Emission shader. Emission ignores scene lights, renders clean at 8 to 16 samples and gives a perfectly hard edge. This is route A of the Toon and cel style (`docs/styles/toon-and-cel.md`); the Toon BSDF route there also works but needs more samples.
2. Face shadow. Add a Data Transfer modifier on the head that copies custom normals from a smooth sphere or egg placed around the head (face corner data, custom normals, nearest face interpolated). The dot product then moves across the face as one clean curve. For hand-set shapes, paint a threshold map instead: a greyscale texture where each pixel stores the light angle at which it turns to shadow; compare it with the horizontal light angle and mirror it when the light crosses the nose.
3. Highlights and eyes. Model eye highlights and the lash line as small separate meshes with emission, placed just in front of the iris. Hair highlight: a band from the dot product of the normal with the view vector, cut by a constant ramp, or a painted mask.
4. Lines. Freestyle with Cycles: `scene.render.use_freestyle = True`, line set with silhouette, border, crease (crease angle about 140 degrees) and material boundary; thickness 2 px; add an Along Stroke thickness modifier for taper. Give the silhouette its own line set at 3 px. Alternative that costs no extra pass: an inverted hull, a Solidify modifier with thickness 0.002 to 0.004 of character height, flipped normals, and a second material slot that is dark emission and transparent on front faces (Geometry node Backfacing into a Mix Shader with Transparent).
5. Mouth and blinks. Three shape keys (closed, half, open) or five vowels, plus a blink. Key them with constant interpolation. Triangular spans at the mouth corners let the open shape keep a drawn outline.
6. Stepping. Animate or retarget on ones, then add the Stepped Interpolation F-curve modifier with step 2 to every bone curve of the character. Leave camera curves alone.
7. Background. Render the character with a transparent film (`film_transparent = True`) and place it over a painted plate from `matte.render`, or render the 3D set separately with soft flat materials and blur it 1 to 2 px.
8. Colour management. Set the view transform to Standard, not Filmic or AgX, or the flat colours shift.
9. Compositing with `ffmpeg.run`: duplicate the frame, blur one copy 20 to 40 px, screen it back at 10 to 20 percent for light diffusion; add a soft-light colour wash; add the lines last if they were rendered as a pass.

### EEVEE route (GPU machines, being built)

Keep the Cycles route above for CPU machines and for today. When EEVEE is live on GPU machines (`scene.render.engine = 'BLENDER_EEVEE'`, the rewritten EEVEE of Blender 5.3), this is the usual anime route. Names below were confirmed in the 5.3 release source.
1. Two tones: Diffuse BSDF into Shader to RGB (`ShaderNodeShaderToRGB`, EEVEE only) into a Color Ramp with constant interpolation, into Emission or straight to the output. The light now comes from real lamps, so one Sun aimed per shot replaces the light vector.
2. Hard shadow edges: on the lamp `use_shadow = True`, `shadow_soft_size = 0`, `use_shadow_jitter = False`; scene `eevee.use_shadows = True`, `eevee.shadow_ray_count = 1`, `eevee.shadow_step_count` 6.
3. No ray tracing or bounce light for a flat look: `eevee.use_raytracing = False`, `eevee.use_fast_gi = False`. Samples: `eevee.taa_render_samples` 32 to 64.
4. Unwanted self-shadow (hair on the face): `object.visible_shadow = False` on the hair, or keep the normal-transfer trick, which works in both engines.
5. Glow: there is no Bloom setting; add a Glare node set to bloom in the compositor.
6. Lines: Freestyle works in both engines; the inverted hull needs `use_backface_culling = True` on the hull material in EEVEE.
7. Transparent hair fringes and lashes: material `surface_render_method = 'BLENDED'` or `'DITHERED'`, with `use_transparent_shadow` as needed.
Which trick needs which engine: Shader to RGB is EEVEE only; the emission dot-product two-tone and the Toon BSDF are Cycles; Freestyle, normal transfer, stepped curves and the hull work in both.

### In a page or shader

- three.js in a HyperFrames page (`web.capture`): `MeshToonMaterial` with a two-pixel gradient map set to nearest filtering gives two tones; outline with a back-face scaled copy; VRM characters load with the three-vrm loader and bring vowel shapes, blink and look-at. Drive every animation from the frame number, never the clock.
- `glsl.render` for effects cuts: speed lines (radial noise stretched along angle, thresholded, masked away from the centre), impact frames (threshold the frame to two colours and invert for 2 to 3 frames), and screen-tone dots.
- 2D characters: layered drawings in `puppet.render` with mouth sprites and a blink sprite; hold curves by writing keys only every second frame.

### On footage

Not a footage style. A filmed performance can drive a drawn face with `video.portrait_animate` only when the still is a human-like face; results on anime faces are not verified.

### Notes that hold on every route

- Confirmed in Blender 5.3 release source: `RenderSettings.use_freestyle`, `line_thickness`, `film_transparent`; line set flags `select_silhouette`, `select_border`, `select_crease`, `select_material_boundary`; `crease_angle`; `LineStyleThicknessModifier_AlongStroke` (`value_min`, `value_max`); `FModifierStepped.frame_step`; Data Transfer modifier `use_loop_data`, `data_types_loops={'CUSTOM_NORMAL'}`, `loop_mapping='POLYINTERP_NEAREST'`; Vector Math `DOT_PRODUCT`, Math `GREATER_THAN`, `ShaderNodeMix` with `data_type='RGBA'`; Solidify `use_flip_normals`, `material_offset`; view transform `Standard`.
- `ShaderNodeShaderToRGB` exists but works only in EEVEE, which is being built for GPU machines; `ShaderNodeBsdfToon` is the Cycles toon node (`component` DIFFUSE or GLOSSY) and is a lit alternative to the emission route.

### Grade and finish

- **View transform:** Standard for 3D sources; drawn cels are already display colours. Work at 24 fps in frames.
- **Contrast:** Cel and background are graded separately, then joined. Darken the lower frame with a black-to-clear gradient set to multiply; brighten the light side with a large blurred ellipse of the light colour at about 60 % opacity.
- **Palette and saturation:** Cel colours stay on the colour design; shadows on cels are a mask given a soft edge (blur about 2 px) and about 50 % strength. Saturation lowered very slightly (about −5 %) at the end.
- **Texture and order:** The 'filter' stack over cel plus background, in order: slight blur then sharpen; a blurred copy (radius about 60) in hard light at 10 %; one at 30 in colour burn; one at 15 in darken at 50 %; a darker blurred copy (100) in colour dodge at 15 %. Line smoothing on aliased lines. Optional light grain.
- **Measure:** Cel fills against the colour design before the filter; highlights after the filter under 0.98; one filter strength per sequence.
- **Apply with:** `web.capture` (CSS blend modes and blur) or `blender.render` compositor (Blur and Mix nodes), `sandbox.run` with FFmpeg `gblur` and `blend`.

### Sound

- **Palette:** Effects are abstract by design: a punch is a burst of noise shaped by a huge reverb, not a recording of a hit. Signature sounds: reverb-built impacts with a frequency shift, rising shimmers for power-ups, sharp sword rings, a high sparkle for a glint, a low drone under tension, sudden silence before the blow. Score: rock band or orchestra with piano and strings; an opening-song energy.
- **Tempo and rhythm:** 130 to 180 bpm in action, 70 to 90 in quiet scenes. Impact frames get a one- or two-frame silence, then the hit.
- **Mix and effects:** Make the body of an impact with reverb used as a sound source (short noise burst into a long bright reverb, then cut the tail hard), then add a frequency shifter for the metallic edge. Loud, bright, compressed: -14 LUFS. No need to place these sounds in a realistic room.
- **Made with:** `sound.patch` (noise, reverb, single-sideband shift), `sound.design`, `sound.resample` (reverse, re-pitch), `music.midi` + `music.render` (Surge XT leads, piano, strings), `mix.build`.

### Operations and skills used today

`blender.render`, `blender.preview`, `blender.check`, `matte.render`, `motion.retarget`, `motion.match`, `human.build` (realistic bodies only), `face.from_audio`, `face.readback`, `puppet.render`, `glsl.render`, `web.capture`, `ffmpeg.run`; skills `render-studio-look-dev`, `render-studio-animation`, `render-box-threejs`.

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "One anime head in three flat tones with a clean shadow edge, one still.",
  "style": "Anime",
  "checks": [
    "skin shows exactly two tones and one edge",
    "no gradient inside a tone",
    "the eye highlight is the brightest pixel"
  ],
  "op": "blender.preview",
  "params": {
    "script": "src/scene.py",
    "frame_start": 1,
    "frame_end": 1,
    "samples": 16
  },
  "sources": [
    "src/look.md",
    "src/scene.py"
  ]
}
```

- `src/look.md`: the look brief.
- `src/scene.py`: clears the startup scene, then builds a simple head (sphere with a pushed chin, two eye discs with a highlight), a Toon BSDF material with two steps for skin and hair in flat colours, one sun from the upper left with no fill, a 85 mm camera, and the Standard view transform.
- The scene script imports `bpy`: write it in the world. It is not kept in this repository.

**Pull.** `blender.preview` with the recipe's parameters writes one `out/frame_NNNN.png` a frame.
**Judge first.** count tone clusters in the face crop with `sandbox.run` (two for skin); `measure.visual` against the reference board.

## Motion

24 frames per second. Characters on twos by default, threes for calm talk, ones for the two to five frames of a fast action. Poses snap: constant interpolation, with one or two smear or in-between drawings on big moves. Hold a pose with nothing moving except hair or cloth tips and a blink (limited animation). Talk moves the mouth only, changing shape every 2 to 3 frames and never more often. Camera pans and zooms are smooth on ones, often a slow push over a held drawing. Impact frames last 1 to 3 frames and are followed by a held pose of at least 6.

## Production

This style follows the `anime-studio` production pipeline (lead skill `render-box-short-film`). The stages below change in this style; the rest run as that pipeline says: `brief`, `script`, `e-konte`, `douga`, `backgrounds`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `design` | Keep characters consistent across cuts with the character designer's models. | `blender.preview`, `measure.layout` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `layout` | Draw a layout for every cut at animation-paper size: cel placement, background structure and camera move. | `blender.preview`, `measure.layout` | `measure.layout`: Legible text: type sits on a flat field or panel with at least 4.5:1 contrast to it, its cap height at least ... |
| `genga` | Default to twos (12 drawings a second); ones and threes are the other timings. | `face.visemes`, `media.join`, `mix.build`, `face.readback` | `measure.visual`: consecutive frames inside a hold compare the same (expect same) and change at each hold's end, at the cadence ... |
| `shiage` | Shade cels warm and backgrounds cool, taking shadow shapes from the key animator's shading lines. | `blender.render` | `measure.grade`: Cel fills against the colour design before the filter; highlights after the filter under 0.98; one filter ... |
| `satsuei` | First and last frames from the First render world on `blender.preview`, judged before the whole piece is made. | `blender.preview`, `image.anime_fx`, `blender.render`, `web.capture` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `edit` | Character design drifting between cuts. | `measure.cuts` | `measure.cuts`: `measure.cuts` matches the storyboard durations |
| `sound` | Tempo and rhythm: 130 to 180 bpm in action, 70 to 90 in quiet scenes. Impact frames get a one- or two-frame silence, then the hit. | `sound.patch`, `sound.design`, `sound.resample`, `music.midi` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `grade-deliver` | View transform: Standard for 3D sources; drawn cels are already display colours. Work at 24 fps in frames. | `web.capture`, `blender.render`, `sandbox.run`, `measure.grade` | `measure.grade`: Signature: run `measure.grade` with `style: "anime"` on each still; it checks drawn lines on the silhouette ... |

## Loop

**Look brief.** Anime adds these lines to `src/look.md`, each with a value: tones, palette, line, face shadow, stepping, mouth, background, compositing, frame rate and shape. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes anime look right"}`; `docs_list {q: "what goes wrong with anime"}`; `docs_list {q: "how do I check anime is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): Count colours: quantise a character crop; each material should resolve to two or three clusters holding over 95 percent of its pixels; Step check: difference consecutive frames inside the character mask; with twos, every second difference should be near zero while the background difference is not; Line width: measure dark-line thickness on a still, 1.5 to 3 px at 1080p. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: count colours: quantise a character crop; each material should resolve to two or three clusters holding over 95 percent of its pixels · 2 the full palette, line and light on that still, check: step check: difference consecutive frames inside the character mask; with twos, every second difference should be near zero while the background difference is not · 3 motion at the look's own cadence (lookup), check: line width: measure dark-line thickness on a still, 1.5 to 3 px at 1080p · 4 texture, grade and finish (lookup), check: mouth timing: `face.readback` on the render against the audio; shape changes no closer than 2 frames; every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- Signature: run `measure.grade` with `style: "anime"` on each still; it checks drawn lines on the silhouette and between materials (`lines.density` 0.5 to 6); lines tinted from the fill beside them, not black (`lines.luma` at least 14); a painted, graded background behind flat cels (`tone.levels` at least 12); cels with hard tone edges, not washes (`tone.smooth_share` at most 30). A take that fails it does not read as this style, however its colours look.
- Legible text: type sits on a flat field or panel with at least 4.5:1 contrast to it, its cap height at least 3 % of the frame's short side (32 px at 1080), facing the camera within 20 degrees and never crossed by line work, grain or a finish; `measure.layout` reads it back (`P01_read`).
- Count colours: quantise a character crop; each material should resolve to two or three clusters holding over 95 percent of its pixels.
- Step check: difference consecutive frames inside the character mask; with twos, every second difference should be near zero while the background difference is not.
- Line width: measure dark-line thickness on a still, 1.5 to 3 px at 1080p.
- Mouth timing: `face.readback` on the render against the audio; shape changes no closer than 2 frames.
- Failure 1, soft gradient shading: a linear ramp or a real light leaked in. Use the emission route with a greater-than node.
- Failure 2, dirty face shadow: real normals. Transfer normals from a proxy sphere or use a threshold map.
- Failure 3, looks like a game cutscene: the character is on ones. Apply stepping to the body and remove motion blur.

## Not available yet

- VRM Add-on for Blender: imports and exports anime avatars with a fixed skeleton, five vowels, blink and spring bones.
- A mouth-cue operation (Rhubarb Lip Sync): timed mouth shapes from a voice take, the right driver for three-shape mouths.
- Holds on twos in `motion.retarget`: stepping as an option instead of a Blender step.
- SMEAR: stretched in-betweens on fast limbs.
- Cats Blender Plugin mixing table: the full viseme set from three sculpted shapes.
- vrm-rigify: animator controls for a VRM character.
- three-vrm: the same avatar in a page.
- Wiggle 2 or closed-form springs: hair and skirt follow-through during holds.
- For the Chibi and super-deformed sub-look: VRM Add-on for Blender.
- For the Fighting-game 2D-look 3D sub-look: On-Twos Retimer; SMEAR.
- For the Game-anime toon sub-look: VRM Add-on for Blender; Wiggle 2.
- For the Impact frames and effects animation sub-look: SMEAR.
- For the Model sheet and line art sub-look: Cats viseme table.
- For the Nineties retro cel sub-look: On-Twos Retimer.
- For the VTuber avatar look sub-look: VRM Add-on for Blender; vrm-rigify; Wiggle 2; Cats viseme table.
- For the grade: Blender compositor finishing recipe; lutgen-rs; film finish step for grain.

Not verified for this page:

- Nothing here was rendered. The emission dot-product route, the normal transfer and the inverted hull are standard methods adapted to Cycles for this page; the tutorials read use EEVEE.
- The threshold-map face shadow comes from game practice and was not found in a Blender tutorial.
- Freestyle speed with Cycles on the hosted machine is unknown.
- `video.portrait_animate` on drawn faces is untested.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Still open (needs a render): Freestyle time per frame under Cycles; whether transferred normals survive the armature; the look of the emission two-tone against a lit set.
- Grade: Values are from an After Effects tutorial at 1680×1000; scale blur radii by frame width. Nothing was rendered.
- Sound: tutorial transcript (reverb as generator, then frequency shift). Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From https://www.youtube.com/watch?v=oKfFi1MpO9c (cited; nothing copied).**
- **What it teaches**: Clean anime face shadows by editing normals, with no add-on and no shadow texture. 2AM, 196k views.
  - Before: no unapplied subdivision on the face; apply the mirror before fixing the centre line. Turn the light's shadow off, so shading comes from normals alone.
  - Add four small reference planes inside the same mesh: one facing front, one facing the side, two turned between. Copy a plane's normal and paste it onto a region of the face. About 90% of the face takes the forward normal; the side of the nose and the area under it take the turned ones. The face then has four normal directions, and the shadow edge jumps cleanly from region to region. Delete the planes.
  - The topology has to carry the shapes: loops around the nose so the shadow edge falls on real edges.
  - The result lives in the mesh, so it survives export and works from any light angle.
- **Operations**: `blender.render`; in script, set custom split normals for the chosen vertex groups.
- **Agent loop**: write source, judge (rotate the light through 180 degrees; the face shows at most four shading regions and no speckle).
- **Does not transfer**: the keyboard steps.
- **Unverified**: the copy and paste of a normal vector is an editor tool whose operator name was not checked (`normals_split_custom_set` exists).

## Sources

- Anime in 3D (modelling, eye and mouth build, Standard colour): https://www.youtube.com/watch?v=4LhvcINgNxU
- Anime blink and lip sync from three shapes: https://www.youtube.com/watch?v=Qyrz4JoMP28
- On twos with the stepped modifier: https://www.youtube.com/watch?v=nLj6Y5OTnjI
- Mixed ones and twos by baking: https://www.youtube.com/watch?v=ZH76nafJ2uI
- Light-reactive toon shader: https://www.youtube.com/watch?v=VE-B4yu4ysk
- Market and examples: https://www.reddit.com/comments/1tli5mm , https://www.reddit.com/comments/1qkuys2
- 3D portrait that reads as 2D (X lead): https://80.lv/articles/stylized-take-on-serie-from-frieren-that-feels-purely-2d
- Chibi and super-deformed: https://www.youtube.com/watch?v=SA_wqmZoNps
- Chibi and super-deformed: https://www.youtube.com/watch?v=MBJlTSq_qT8
- Fighting-game 2D-look 3D: https://www.youtube.com/watch?v=234m7y8D3cE
- Fighting-game 2D-look 3D: https://www.youtube.com/watch?v=kZsboyfs-L4
- Game-anime toon: https://www.youtube.com/watch?v=JdCGi2R4-Ug
- Game-anime toon: https://www.youtube.com/watch?v=7Pi5AUwyIJU
- Impact frames and effects animation: https://www.youtube.com/watch?v=CtO_XE2Nrho
- Impact frames and effects animation: https://www.youtube.com/watch?v=jW0lT1kZlWA
- Luminous painted-sky anime: https://www.youtube.com/watch?v=tbWBIT28Zts
- Luminous painted-sky anime: https://www.youtube.com/watch?v=m4aOZm6auxQ
- Model sheet and line art: https://www.youtube.com/watch?v=Qyrz4JoMP28
- Model sheet and line art: https://www.youtube.com/watch?v=4LhvcINgNxU
- Nineties retro cel: https://www.youtube.com/watch?v=ZsvZsVPhTVs
- Nineties retro cel: https://www.youtube.com/watch?v=4LhvcINgNxU
- Painterly pastoral anime: https://www.youtube.com/watch?v=DEgzuMmJtu8
- Painterly pastoral anime: https://www.youtube.com/watch?v=6ggBcfWhikA
- VTuber avatar look: https://www.youtube.com/watch?v=c4r48vWwfyk
- VTuber avatar look: https://www.youtube.com/watch?v=BLi_FlDYVo4
- Grade: https://www.youtube.com/watch?v=MN518F3vOvE
- Grade: https://www.youtube.com/watch?v=tbWBIT28Zts
- Sound: https://www.youtube.com/watch?v=8uJnIijUnX8
- **Practice restated from** https://www.youtube.com/watch?v=oKfFi1MpO9c (cited; nothing copied)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `blender.preview` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/scene.py`) once · search: "Anime", "anime style", "world.render.json"
2. **Fix the look** (write tones, palette, line, face shadow, stepping, mouth, background to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `blender.preview` · world `world_change` · check: Signature: run `measure.grade` with `style: "anime"` on each still; it checks drawn lines on the silhouette and between materials (`lines.density` 0.5 to 20); lines tinted from the fill beside them, not black (`lines.luma` at least 14); a painted, graded background behind flat cels (`tone.levels` at least 15); cels with hard tone edges, not washes (`tone.smooth_share` at most 30) · search: "japanese animation", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `blender.preview` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Luminous painted-sky anime", "Nineties retro cel"
4. **Lay out the assembly** (a stub that renders nothing at `src/pieces/character.py`, `src/pieces/background.py`, `src/pieces/effects.py`; name them in `sources`; the main file calls them in order; `owners.json` gives each its branch) · ops `blender.preview` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build character** on its own branch (`src/pieces/character.py`: the toon character and its outline; rendered alone with the trunk's op and params) · ops `blender.preview`, `motion.retarget`, `human.build` · world `world_branch`, `world_change` · check: Signature: run `measure.grade` with `style: "anime"` on each still; it checks drawn lines on the silhouette and between materials (`lines.density` 0.5 to 6); lines tinted from the fill beside them, not black (`lines.luma` at least 14); a painted, graded background behind flat cels (`tone.levels` at least 15); cels with hard tone edges, not washes (`tone.smooth_share` at most 30) · search: "anime character"
6. **Build background** on its own branch (`src/pieces/background.py`: the painted sky and set; rendered alone with the trunk's op and params) · ops `blender.preview`, `motion.retarget`, `human.build` · world `world_branch`, `world_change` · check: Signature: run `measure.grade` with `style: "anime"` on each still; it checks drawn lines on the silhouette and between materials (`lines.density` 0.5 to 6); lines tinted from the fill beside them, not black (`lines.luma` at least 14); a painted, graded background behind flat cels (`tone.levels` at least 15); cels with hard tone edges, not washes (`tone.smooth_share` at most 30) · search: "anime background"
7. **Build effects** on its own branch (`src/pieces/effects.py`: impact frames and effect shapes; rendered alone with the trunk's op and params) · ops `blender.preview`, `motion.retarget`, `human.build` · world `world_branch`, `world_change` · check: Signature: run `measure.grade` with `style: "anime"` on each still; it checks drawn lines on the silhouette and between materials (`lines.density` 0.5 to 6); lines tinted from the fill beside them, not black (`lines.luma` at least 14); a painted, graded background behind flat cels (`tone.levels` at least 15); cels with hard tone edges, not washes (`tone.smooth_share` at most 30) · search: "anime effects"
8. **Assemble** (Assemble by merge below) · ops `blender.preview` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `blender.render`, `blender.check` · world `world_change` · check: every item under Checks, legible text included · search: "Anime grade", "Anime sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`character` builds `src/pieces/character.py`; `background` builds `src/pieces/background.py`; `effects` builds `src/pieces/effects.py` · merge order: background first (it fixes horizon and light), then character, then effects; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: the toon ramp and outline width live in trunk's `src/look.md`; the `.blend` is rebuilt from the merged scripts (`recompute`). The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Luminous painted-sky anime sub-look's values into `src/look.md`, take-b the Nineties retro cel values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
