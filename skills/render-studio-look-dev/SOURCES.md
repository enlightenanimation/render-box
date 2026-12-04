# Sources

All text and code in this skill are our own. Sources were read to learn a method; none is copied.

- mg-styles-15 (prompts and harness) — https://github.com/Vincentwei1021/mg-styles-15 — MIT per README, LICENSE file not opened — a four-part style prompt (output spec, technical route, creative seed, signature features) with the shared parts repeated word for word.
- Montage style-preset harness (X post) — no repository found, licence unstated — a named style preset loaded as a fixed contract instead of re-describing the style each time.
- Bus stop in five render styles (X post) — no URL kept, licence unstated; the film-look tool it used is GPL-3.0 and is never linked in — freeze the geometry and make styles by swapping materials, lights and render path, judged first on a clay pass.
- JSON retexture style card (X post) — no URL kept, licence unstated — a structured material and light spec reused across a set for a repeatable look.
- CANVAS (training-free storyboard continuity) — https://arxiv.org/html/2604.13452v1 — CC BY 4.0 (paper) — stored character and location anchors matter more than candidate selection.
- Grading mixed sources and night interiors (our research note) drawing on AgX — https://github.com/EaryChow/AgX — licence not stated on its page — tone-map once, match display-referred clips in display space; night key and fill values are our starting heuristics.
- CIE76 colour difference and sRGB to CIELAB (D65) — published CIE and IEC formulas, no licence needed — the palette distance in `look_measure.py`.
- Grounding DINO (in the image behind `image.detect`) — https://github.com/IDEA-Research/GroundingDINO — Apache-2.0 — text-prompted boxes for crop sheets.
- rembg (in the image behind `image.remove_background`) — https://github.com/danielgatis/rembg — MIT — cutouts for silhouette masks.
