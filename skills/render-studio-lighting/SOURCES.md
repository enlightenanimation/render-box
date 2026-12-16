# Sources

All text in this skill is our own. Sources were read for method only; nothing was copied.

- blender-kitchen, https://github.com/0xMulight/blender-kitchen, MIT: the three-layer light (warm sun through the window, cool sky-portal fill, warm 2700-3200 K practicals plus bounce), Cycles adaptive sampling near 0.02 with OpenImageDenoise, and a self-check for blown lights.
- Bus stop in five render styles, https://x.com/lemomo_ai/status/2125492181313925366, licence unstated (post text, learn only; the spektrafilm tool it uses is GPL-3.0 and is not used): judge form and light on a grey clay pass before any look, and keep geometry fixed while light and material vary.
- OpenImageDenoise, https://github.com/OpenImageDenoise/oidn, Apache-2.0: CPU denoising with high and balanced quality modes; Blender bundles it.
- AgX (EaryChow fork), https://github.com/EaryChow/AgX, licence not stated on its page (not re-hosted): one view transform forming scene-linear render data into a display image.
- FFmpeg filter documentation for signalstats and waveform, https://ffmpeg.org/ffmpeg-filters.html, FFmpeg documentation (LGPL project): what luma percentiles, hue median and waveform scopes measure; the project's critique showed global limits fail deliberate night looks, so targets are per shot.
- colour-science, https://github.com/colour-science/colour, BSD-3-Clause: colour maths available in the open image's light set.
- Google Veo prompt guide, https://docs.cloud.google.com/vertex-ai/generative-ai/docs/video/video-gen-prompt-guide, vendor documentation without a stated licence (paraphrased only): lighting vocabulary that video models respond to.
- BlenderGym, https://blendergym.github.io, licence unstated: vision verifiers trail people most on lighting colour, so light is measured.
- Colour, light and matte follow-up and the cinematography report (this project's research folder, our own text): night-interior numbers (kelvin, power share, 6:1 to 10:1 ratio, exposure levels), tone-map-once rule, per-shot colour targets, noise-bias check.
- Blender, https://www.blender.org, GPL (run as a separate program): Cycles CPU, Blackbody node, AgX view transform.
- This repository's licence rule: a file that imports `bpy` is GPL-3.0-or-later and never lives here (ours are in render-box-blender, and the export refuses one), which is why the shipped check scripts are numpy-only and the Blender scripts stay the agent's own.
