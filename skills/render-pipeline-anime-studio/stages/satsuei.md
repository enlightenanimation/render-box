# Stage 10, `satsuei`: photography and compositing

**For.** Put each cut together as the camera saw it: painted cels over the background, the camera work from the
layout, and the light the cut needs (glow, blur, lens flare, speed and focus lines, impact flashes).

**Takes.** From `shiage`: the cels. From `backgrounds`: the painted background at full pan size. From `layout`: the
camera's start and end frames and moves.

**Makes.** `cuts/<cut>/cut.mp4` at the delivery size and 24 fps, and `cuts/<cut>/satsuei.json`: the layers, their
order, the camera path per frame, and each effect with its frames.

**Operations.** `ffmpeg.run` composites: the background cropped along the camera path, each cel layer halved to
the delivery size with an area filter (`scale` with `flags=area`) and overlaid in order, glow as a blurred copy of the bright areas added back, depth blur on the background only. `image.anime_fx`
makes speed lines, focus lines, sparkles and impact frames
(`{"op": "image.anime_fx", "params": {"kind": "focus_lines", "frames": 12, "hold": 2}}`); pin them to a moving
character with `video.point_track` and lay them over with `ffmpeg.run`. Keep redrawn lines light (`density` 30 or
less, laid at about 60 percent opacity with `colorchannelmixer=aa=0.6`): dense lines at full strength change enough of
the picture each redraw that `measure.cuts` reads every one as a cut, and so does a viewer's eye. `video.steady_style` only when a background
was painted frame by frame and flickers.

**Settings that matter.** Camera moves are smooth (every frame) while the drawings stay stepped; no motion blur on
stepped cels. Impact flashes 2 to 4 frames, and never more than three flashes in any second (the broadcast flash rule). Diffusion
is a blurred copy laid over in screen mode at low strength, not a blur of the frame. Glow on lights and highlights only, so faces keep their swatches.

**Check that ends the round (rushes).** On the composited cut: `cel_check.py` with `--sheet` and `--mask` still
passes with `--holds-only`, the mask being the pixels opaque in every cel of the cut (halved; where no pixel is, as when a figure hops or
crosses frame, run it once per held drawing on that drawing's frames, its own opaque pixels eroded as the mask), which proves the photography kept the
stepped timing under a moving camera; where the layout has a pan, the background alone (the pixels outside the cel mask, not a flat patch of
sky, which shows no change) changes on every frame; `measure.grade`
shows the background cooler than the cels; the cut's length equals its e-konte frames. Watched once in rushes.

**World holds after.** The cut's video and its compositing record, committed as the cut's satsuei version.

**Usual failures.** A camera pan stepped on twos with the drawings (it judders); a pan slower than one whole pixel a
frame at delivery size, or eased down to that speed, which holds on some frames because a crop moves in whole pixels
(keep a strip pan at one constant speed of at least 1 px a frame, or move the background at twice size and halve); glow over the whole frame, washing
the colour model; effects lines left on through a cut change.

**Hosted.** Code route; a frontier video model may make a one-off light effect plate (frontier first), judged by
the same rushes check, laid under the cels.

**Ask the index.** "How do I make anime focus lines and pin them to a moving point?" "Why does my pan judder?"

**Sources.** `SOURCES.md`: the anime production guide (frames are composited and filmed on a computer), the anime
style lessons (glow, speed lines and lens effects at compositing), OpenToonz on compositing in the Xsheet.
Practice: characters and backgrounds in one light
(light bleeding over line edges, diffusion, tinted trace lines, fine grain); the faults are effects stacked until
the drawing is covered; check with effects off and count flashes.
