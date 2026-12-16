# Field notes for render-box-manim

Notes in our own words from published guides and skills, one section a source (all listed in `SOURCES.md`). Operation names were checked against this release; a name marked "proposed" does not exist. A tool named here that the skill does not teach is not installed: verify before relying on it.

### Yusuke710/manim-skill/skills/manim-skill/SKILL.md (MIT)

**What it teaches that this skill lacks**

- One scene class per beat, named for its content (Scene1_Introduction, Scene2_DerivePDE): a note on one beat re-renders one class, not the film.
- Render settings live in the script: pixel size, frame size and rate. Drafts at 854x480 and 15 fps (16:9; frame 16x9) or 480x854 (9:16; frame 9x16).
- `MathTex` for formulas; prefer `Tex` to `Text` for prose, because the Pango text path can space letters oddly.
- Narration is written first as one line per clip; speech runs about 2.5 words a second, and each scene's waits are sized to its clip's measured length.
- Scene files land under `media/videos/<script>/<height>p<rate>/SceneName.mp4`; a concat list joins them in order.
- Feedback is addressed by time and scene name ("0:07 Scene3: label overlaps the triangle"), which maps straight to one class.
- Finish means the video exists and was probed and looked at, not that the script was written.

**Where it sits in the agent loop:** write source (scene per class), render, judge, iterate by scene.

**What does not transfer:** Their local speech tool and viewer: ours are audio.speak, media.join and video.frames. Checked in ops.py: manim.render takes `script` and `scene` (both required) and renders one Scene class per call to out/<scene>.<format>; quality l is 480p15; `trace: true` also writes an object log that measure.trace can score. One class per beat therefore means one call per beat.
