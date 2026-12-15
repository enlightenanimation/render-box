# Sources: render-box-lottie-thorvg

Every sentence and every line of code in this skill was written for it; nothing below was copied.

- ThorVG, https://github.com/thorvg/thorvg, MIT: a CPU rasteriser for Lottie and SVG; Lottie expressions are off unless built in. The Lottie support list at https://github.com/thorvg/thorvg/wiki/Lottie-Support (wiki licence unstated, learn only) set the authoring subset.
- thorvg-python (laggykiller), https://github.com/laggykiller/thorvg-python, LGPL-2.1: the bindings the image loads; the calls in `thorvg_frames.py` follow the image's own build check (`images/render_cpu.sh`), not the README, which was not copied.
- lottie-web (airbnb), https://github.com/airbnb/lottie-web, MIT: the engine's `lottie.render` player (5.13.0, SVG renderer, `goToAndStop` by frame).
- diffusionstudio/lottie text-to-lottie skill, https://github.com/diffusionstudio/lottie, MIT (repo): check frame 0, the middle and the last frame (op - 1) before calling a file done; look for blank canvases, missing assets and layer order.
- Lottie Animation Community specification, https://lottie.github.io/lottie-spec/latest/, Community Specification License 1.0 (not reviewed for re-hosting), learn only: the Bodymovin structure (layers, shapes, transforms, keyframe tangents) used to write the template by hand.

## Lane and field notes

Every note is in our own words. A source with no stated licence gave facts only.

- **LottieFiles/dotlottie-web/SKILL.md (MIT)**, https://github.com/LottieFiles/dotlottie-web: notes in `field-notes.md`.
