# face.from_audio

Render Box operation · `op:face.from_audio`

Animates a 3D face from a spoken line with NVIDIA Audio2Face-3D v3.0 (NVIDIA Open Model License), on a GPU machine (a G4, then an L4).

- Source: ops.py (OPS['face.from_audio'])
- Status: offered
- State: world_source
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: audio driven face, face.from_audio, speech to facial curves, 音频驱动表情

## Guidance

Animates a 3D face from a spoken line with NVIDIA Audio2Face-3D v3.0 (NVIDIA Open Model License), on a GPU machine (a G4, then an L4). audio is the line (any sound file; read at 16 kHz mono, at most 120 s). identity is the model's speaking style: Claire, James or Mark (default). emotion is an optional .json input, {"keys": [{"t": seconds, "joy": 0.6, ...}]}, over the model's ten emotions (amazement, anger, cheekiness, disgust, fear, grief, joy, outofbreath, pain, sadness), each 0 to 1, linear between keys and held past the ends; without it the face is neutral in mood. seed (default 0) draws the model's noise: the same line, identity, emotion and seed give the same curves. Writes out/face.json: at fps (60, the model's rate, or 30) the 52 ARKit blendshape curves (jawOpen, mouthClose, eyeBlinkLeft and the rest, by name), 16 tongue curves, the lower jaw's 4x4 transform (column-major) and each eye's rotation, frame i at i / fps seconds of the line; and out/report.json with the model's revision, the seed and the solve's fit. The curves are solved as the Audio2Face-3D SDK solves them; eye-look shapes stay 0 because the eyes come as rotations. Key the curves onto shape keys of the same names (render-studio-animation). Nobody's face or voice is copied: the identities are the model's own. It takes no consent record: it draws no person's likeness and changes nobody's words, it only moves a 3D face's shape keys; a line spoken in a cloned or converted voice carries that operation's own record. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: world source. Save only editable source selected for reuse. Merge text by unit or line. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for a 3D face mesh animated from a voice recording. Not for 2D, cartoon or puppet mouths: use face.visemes.

## Choice

- Best for: a 3D face mesh animated from a voice recording
- Not for: 2D, cartoon or puppet mouths
- Instead: `face.visemes`
- Costs: cpu on g4, l4, start 45.0 s, 1.0 s per input_second (estimate), 4.0 GiB VRAM
- Limits: read at 16 kHz mono, at most 120 s); each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a ; wall 1200 s
- Model: NVIDIA Audio2Face-3D v3.0
- Evidence (best_for, row): ops.py OPS['face.from_audio'] guidance
- Evidence (costs, estimate): estimate from a G4 measurement of the same steps, 8 Dec 2026: a 10 s line's network in 0.19 s on the GPU and 2.4 to 4 s on 48 CPU threads, its blendshape solve 
- Evidence (limits, row): ops.py OPS['face.from_audio'] params and guidance
- Evidence (instead, row): ops.py OPS['face.visemes'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Linked from

- [LAM Audio2Expression](../repo/aigc3d--lam_audio2expression.md) (`repo:aigc3d/lam_audio2expression`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-glsl](../skill/render-box-glsl.md) (`skill:render-box-glsl`) uses this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-short-film](../skill/render-box-short-film.md) (`skill:render-box-short-film`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this
- [render-pipeline-cut-out-2d](../skill/render-pipeline-cut-out-2d.md) (`skill:render-pipeline-cut-out-2d`) uses this
- [render-pipeline-game-cinematics](../skill/render-pipeline-game-cinematics.md) (`skill:render-pipeline-game-cinematics`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Performance-driven broadcast puppet](../style/2d-cut-out-and-rigged-puppet--performance-driven-broadcast-puppet.md) (`style:2d-cut-out-and-rigged-puppet/performance-driven-broadcast-puppet`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this
- [VTuber avatar look](../style/anime--vtuber-avatar-look.md) (`style:anime/vtuber-avatar-look`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [NVIDIA Audio2Face-3D v3.0 model card](https://huggingface.co/nvidia/Audio2Face-3D-v3.0) · Reviewed 2026-12-12 · face.from_audio maps a spoken line to facial animation on the hosted GPU route. The identity setting chooses a preset speaking style. Measure lip closure times on the destination rig.
  **Limit** · The model uses the NVIDIA Open Model License. Obtain authorization for source material separately and use independent annotations to verify synchronization.
