---
name: render-box-explainer
description: Make a narrated explainer - script, voice, storyboard, scenes timed to the voice, music, effects and a social cut - as flat 2D, whiteboard, maths lesson, isometric or 3D, e-learning chapters, kids animation or a character-led piece. Use it for "a 60 second video that explains how our product works", "turn this article into an animated lesson", "a whiteboard video about compound interest", "explain this algorithm step by step", "a short for kids about why the sky is blue". Not for a product shown for desire, a screen recording of an app, a story led by charts or archive, or a person on camera.
---

# Explainer

Use it when the goal is understanding. Send a product shown for desire to `render-box-product-ad`, a screen recording of an app to `render-box-app-and-website-demo`, a story led by charts or archive to `render-box-data-and-documentary-story`, and a person on camera to `render-box-talking-presenter`.

## What done looks like

- One video: 60 to 90 seconds for a commissioned explainer, 30 to 60 for a social cut, 3 to 8 minutes for a lesson. 16:9 at 1920x1080 and 30 fps by default; 9:16 at 1080x1920 with captions for social.
- Narration, a music bed and a few sound effects, mixed.
- Checks passed: every narration sentence has a matching visual beat; each scene change is within 2 frames of its planned time; all on-screen text is at least 4 percent of the frame height and inside the safe area; it reads with the sound off; narration loudness is on target (`render-box-audio`); the frame is never static for more than 2 seconds.

## Define the look first

Write these before any render:

- **`brief.md`:** the one thing the viewer should understand, who they are, what they do next.
- **`script.md`:** about 150 words a minute, short sentences, one idea each.
- **`look.json`:** the style (Flat vector by default), palette, type, easing, line.
- **`beats.json`:** one row per sentence: text, start and end (filled after the voice is made), the visual idea, its scene, the motion that enters and leaves.
- **`kit/`:** the reusable parts: characters, icons, a background, a title card.
- **From the person:** logo and brand colours if any, the facts and figures, a yes on the script and on the storyboard.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Flat vector, sub-look Flat character animation: goal: Explain a three-step process with a flat host and props · look: 5 or fewer fills per character; One shadow tone 15% darker; Labels at least 4% of frame height; One idea on screen at a time; Ground colour stays the same across scenes · fixed: what the person supplied (product, logo, footage, words, data) · checks: `measure.layout`: no overlap, margins 6% or more; tesseract in `sandbox.run` reads every label (`measure.text_match` scores a picture against a described subject and reads no letters); each reveal holds 1 s or more; then seen: it reads at phone size and nothing looks unfinished · judge at: each reveal time plus 0.5 s · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-explainer`; the style file, here `docs/styles/flat-vector.md`; `render-box-vision-measure` (for `measure.layout`, `measure.text_match`); `render-box-web-motion-libraries` (for `web.capture`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with explainer"}`; `docs_list {q: "what number passes for explainer"}`; `docs_list {q: "what should I do first on explainer"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/index.html` · `src/timeline.js` · `src/beats.json` · `src/script.txt`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `web.capture {fps: 30, seconds: 12}` on `src/index.html` as saved in the recipe; it writes the page as video. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At each reveal time plus 0.5 s: `measure.layout`: no overlap, margins 6 percent or more; tesseract in `sandbox.run` reads every label (`measure.text_match` scores a picture against a described subject and reads no letters); each reveal holds 1 s or more. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 grey boxes and placeholder labels on the beat times, check: boxes sit on the beat times; no overlap · 2 final drawings, still, check: every label is read; margins 6 percent or more · 3 entrances keyed to word times (lookup), check: each entrance 1 to 2 frames before its word · 4 idle motion and exits (lookup), check: each reveal holds 1 s or more · 5 colour, texture and finish pass (lookup), check: palette as briefed; labels still read · 6 voice, music and sound mixed (lookup), check: length equals the voice take within 0.2 s. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **mixed**. Best for illustrative scenes, b-roll and narration. Not for diagrams, numbers, labels or type: use the code route (diagram, chart, type). Hosted route: narration (speech) > illustrative shots (video from text) > diagrams and type in Render Box.

## Steps

1. **Script.** Write `script.md`; check the word count against the length; get the person's yes.
2. **Voice.** `audio.speak {script, language, seed}` with a direction (calm, clear, medium pace). Run `audio.transcribe` on the result for word times and fill the starts and ends in `beats.json` from the sentence boundaries. Check the total length and run `audio.line_check` for misread words. Rewrite a sentence that runs long; never speed the voice.
3. **Storyboard.** One still per beat: a small SVG or a page state. Render them as items of one `web.snapshot` call and tile them with `image.sheet`. Each picture must present the idea rather than repeat the words, with one focal element and a consistent kit. Get the yes here; it is the cheapest place to change direction.
4. **Kit.** Build the reusable parts as SVG groups with ids on the moving pieces. Look for icons with `library_search` before drawing new ones.
5. **Scenes.** One composition per scene (`render-box-pages`), its length taken from `beats.json` so the picture follows the voice; each registers a seekable timeline. Enter, hold with one idle motion, exit. 5a. **Charts that change form** (bars to a pie, one series splitting into many): a Vizzu chart in the scene (`vendor/vizzu/vizzu.min.js`, an ES module): play its `chart.animate` chain once, pause the control, and on each
   seek call `control.seek(percent)` then `chart.feature.rendering.update()`. Check the end state of each step with
   `measure.chart_truth`.
6. **Check stills.** `web.snapshot` at the middle of each beat. Fix layout here, with `measure.layout` on the page's layout file.
7. **Capture.** One `web.capture` of the root page with `seconds` left out. Check `measure.cuts` against the planned scene changes.
8. **Sound.** Music from the library or `music.render`; hits and whooshes from the library or `sound.design` on entrances; `mix.build` with the narration, the music ducked under it, and the effects.
9. **Social cut.** Word or phrase captions from the transcript, laid out again for 9:16 (see `render-box-social-short-with-captions`); never crop the 16:9 film.
10. **Join and deliver.** `ffmpeg.run` lays the mix under the capture; then `media.verify` and `sound.measure`.

When a result is weak, branch at the step that owns it: a dull scene is a storyboard problem (step 3), a rushed scene is a script problem (step 1), a muddy frame is a look problem (`look.json`).

A worked source for the smallest version is in `examples/common/grid/explainer/` (written from reading, not run).

## Add complexity in this order

1. The voice over still storyboard frames with cuts. If this animatic does not explain the idea, animation will not save it.
2. Entrances and exits for each element.
3. Transitions that carry a shape or colour between scenes.
4. Idle motion so no frame is dead.
5. A recurring character or mascot (a cut-out rig through `puppet.render`).
6. Charts and numbers that animate from data.
7. Sound effects on entrances, then music.
8. Captions and the 9:16 layout.

## Sub-kinds

- **2D flat explainer** (default): the steps above with the Flat vector style.
- **Whiteboard:** each illustration is a set of ordered strokes revealed at pen speed (600 to 1,200 px of path a second), outline before detail before fill; a hand is optional. Style: Hand-drawn sketch and doodle. Step 5 becomes draw-on timelines whose length comes from the path length, fitted inside the beat.
- **Maths and science lesson:** one `manim.render` scene per beat (`render-box-manim`), with the narration length setting each scene's waits. Longer, slower, one transformation at a time.
- **Isometric or 3D explainer:** scenes in Blender (`blender.render`) from the same beats file. Costlier per scene, so approve the storyboard as clay stills first.
- **E-learning lesson:** 3 to 8 minutes in chapters, a title card per chapter, a recap, an optional quiz frame; several captures joined with `media.join`.
- **Kids animation:** a brighter palette, a character on screen most of the time, 100 to 120 words a minute, bigger type, a sound effect on every action.
- **Crowdfunding or pitch explainer:** problem, product, proof, ask; real product pictures or screens mixed in; a closing title card held 3 seconds.
- **Character-led explainer:** a cut-out presenter with lip movement (`puppet.render` with `face` from `face.from_audio`) beside the graphics.
- **Diagram-led:** `mermaid.render` and `graphviz.render` make the diagrams; the page animates them.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Isometric and miniature (`isometric-and-miniature`) | core | A named marketplace sub-kind: processes and systems shown as small worlds seen from above. | no isometric icon or building kit in the library |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | core | The whiteboard explainer: drawings appear at pen speed and finish with the sentence. | no stroke-order tool: paths reveal in file order unless sorted by a script |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | core | Character-led and kids explainers: a presenter puppet beside the graphics. | rigs are hand-written files; mouth uses one jaw-open value |
| Flat vector (`flat-vector`) | core | The default paid explainer look; scene lengths come from the narration. | no shape morph helper; no transitions in the library |
| Motion graphics (`motion-graphics`) | core | Brand and product explainers with grids, charts and carried transitions. | no transitions in the library |
| Stylized 3D (`stylized-3d`) | works | Sold as the 3D explainer; soft shapes and simple characters, scenes timed from the voice. | no scene-length-from-audio helper for Blender scenes |
| Toon and cel (`toon-and-cel`) | works | Character-led lessons; flat shading keeps renders fast. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Low poly scenes render fast and read clearly; common for tech and game topics. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Paper cut-out explainers are a known look; step poses on twos and add hard shadows. | no paper texture and torn-edge kit |
| Kinetic typography (`kinetic-typography`) | works | For explainers watched muted: key words timed to the voice carry the argument. | nothing |
| Pixel art (`pixel-art`) | works | Game and retro-computing topics; keep text in a pixel font at whole multiples. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | works | The maths-lesson look: thin lines and curves that draw on and transform. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | History explainers built from archive pictures; overlaps Data and documentary story. | nothing |
| Footage with VFX (`footage-with-vfx`) | works | Live footage with drawn callouts and labels tracked on top. | no single call for alpha video from a page; the index has a method (transparent ProRes master, then derived alpha videos) but no operation |
| Photoreal 3D (`photoreal-3d`) | rare | Used for medical and engineering explainers where the real object must be shown; costly per scene, so storyboard in clay first. | nothing |
| Anime (`anime`) | rare | Occasional for study channels; the anime look adds cost without helping clarity. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Possible for story-like lessons; slow to make. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | rare | History and nature lessons as painted plates with slow moves. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Editorial or historical tone; line density must stay readable at phone size. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | Abstract forms as metaphors; rarely clearer than flat shapes. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | rare | Premium tech explainers use glass objects as icons; slow to render. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | A zine or early-computer flavour over an otherwise flat explainer. | nothing |
| Shader and generative (`shader-and-generative`) | rare | Generative backgrounds behind diagrams; the generative system is rarely the explanation itself, except for maths topics. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | Used as a framing device (a retro terminal explaining something). | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | rare | Two or three ink colours give an editorial tone; otherwise the flat vector route. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | A scanned place or object as the thing being explained (heritage, real estate). | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | Early-90s teen sub-look. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Label parts with thin leader lines. | nothing |

## Sound

Clear voiceover is the spine, a neutral bed 20 dB under it, one sound per on-screen event; -16.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Scene changes | `measure.cuts {cuts, tolerance_frames: 2}` | within 2 frames of plan |
| Text | `measure.layout` | at least 4 percent of frame height, inside the safe area |
| Narration read correctly | `audio.line_check` | inside its word error limit |
| Loudness | `sound.measure {target_lufs: -16}` | inside tolerance |
| Pace | `script.md` | about 150 words a minute, 100 to 120 for kids |
| Delivery file | `media.verify` | size, frame rate, duration |

## Stroke-order reveals

`svg.strokes` puts a drawing's strokes in pen order (nearest end next, from the top left), can roughen them (`rough`), and writes `strokes.svg`, which draws itself on; record it with `web.capture` for the time `strokes.json` gives.

## Not available yet

- A scene engine whose length waits on the audio by itself, and a tie between each Manim block and its narration line: the beats file does this by hand.
- Mouth cues for a cut-out presenter as an operation, and a rig made from a layered character file.
- Morph libraries, ready-made shader wipes, state-changing chart libraries and stroke-order reveal libraries, unless the page ships them in `vendor/`.

A puppet made for `puppet.render` plays live elsewhere through `puppet.export`: `format: "dragonbones"` for game engines, `format: "lottie"` for pages and `lottie.render`.

A shape that turns into another shape (a dot into a pin, a blob into the word mark) is `svg.morph`: `from` and `to` are SVG drawings, `out/morph.mp4` the move and `out/morph/NNNN.svg` each frame as flat paths; `from` alone just flattens a drawing (arcs, curves, transforms) for a tool that reads straight paths only. A puppet limb that should bend, not hinge, takes `bend` in `puppet.render`'s rig (a strip mesh skinned toward its child part).

Procedure in the world tree: `procedure.md` beside this page.
## Hand-drawn from clean vector art (svg2roughjs)

Draw the art as clean SVG, then load `vendor/svg2roughjs.umd.min.js` in a `web.capture` page and redraw it with `new svg2roughjs.Svg2Roughjs(target, svg2roughjs.OutputType.SVG)`, a fixed `seed` and a `roughConfig` (`roughness` about 1 to 2, `fillStyle: 'hachure'`), then `await sketch()`. Keep the seed fixed across the seek or the strokes boil; change it every few frames on purpose for a boiling-line look. Source: https://github.com/fskpf/svg2roughjs (MIT). For a command-line demo, `terminal.record` types a VHS tape into a real bash behind ttyd 1.7.4, shows it in the image's Chrome and writes `out/terminal.mp4`, `.gif` or `.webm`.

## A thin or phone-quality voice (audio.restore)

`audio.restore {audio, input_rate, denoise}` gives a band-limited or noisy speech take back as full-band 48 kHz speech with LavaSR v2 (Apache-2.0, 57 MB, CPU). Set `input_rate` to the band the take truly carries, not its file rate: 8000 for a phone call, 16000 for most voice notes, archive interviews and TTS, 22050 or 24000 for a dull podcast. Read `out/restore.json`: `high_band_gain_db` must be positive (the call fails under 3 dB); then run `audio.transcribe` on the input and on `out/restored.wav` and keep the restore only when the words match. The output is mono, 48 kHz and exactly the input's length, so it replaces the take on a timeline. Best for: phone or Zoom interviews, archive voices and thin TTS lines cut beside studio speech. Not for: music or effects, steady room noise on a full-band take (`audio.clean`), or changing whose voice it is.
