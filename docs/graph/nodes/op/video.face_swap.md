# video.face_swap

Render Box operation · `op:video.face_swap`

Puts a person's own face on the face in a clip, on every frame, with FLUX.2 klein 4B (Black Forest Labs, Apache-2.0, 15.98 GB) and the BFS head-swap adapter (Alissonerdx, MIT, 0.37 GB) on a GPU machine.

- Source: ops.py (OPS['video.face_swap'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · g4
- Also called: video.face_swap, 视频换脸

## Guidance

Puts a person's own face on the face in a clip, on every frame, with FLUX.2 klein 4B (Black Forest Labs, Apache-2.0, 15.98 GB) and the BFS head-swap adapter (Alissonerdx, MIT, 0.37 GB) on a GPU machine. Use it only for a person's own face, with the documented consent of that person and of the person in the clip; the adapter's own page forbids public figures and people who have not consented. Read the render-box-identity skill first. video is the clip (one shot, at most max_frames frames, default 300, never more than 900: cut longer clips into shots), face a clear picture of the person's own face. The largest face is followed through the clip (YuNet, MIT; a frame with no face takes the box between its neighbours), cut with margin (default 0.6 of its size, because the adapter replaces the whole head), edited at size pixels (default 512) with the same seed on every frame, steadied over steady_frames neighbouring frames (default 3; 1 turns it off) and feathered back; the sound is the source's. Writes out/swapped.mp4 and out/report.json: identity (the cosine of video.face_match against face, before and after, on every fifth frame; same person from 0.363) and flicker (the change between neighbouring frames inside the face against outside it, for the source and the output, and steady true or false). If steady is false or frames_under_it is not 0, raise steady_frames or change seed, and look at the clip in motion either way. The weights are not in the image: a machine pulls them the first time (16.35 GB), and a service that has not mirrored them answers WEIGHTS_NOT_MIRRORED. Built and tested with a stand-in model only: no real edit has run, and its speed is unmeasured. For a filmed donor plate instead of a generated face, use video.face_replace. consent is the render.consent.v1 .json record: project, document (where the signed permission is kept), disclosure, face_rights (the person whose face is used), target_rights (the person in the clip) and non_deceptive, each exactly true, and inputs, the sha256 of video and face of this call. A call without it is refused before any machine; a record that grants less, or was made for other files, is refused CONSENT_REQUIRED or CONSENT_MISMATCH before any weight is pulled or any model loads, and the report keeps the record's hash. This image's default video is H.264 (x264) with AAC in MP4. State: files. A file selected for reuse as a source asset is taken whole, never merged. Best for a consenting person's own face on every frame, GPU. Not for donor plates: use video.face_replace.

## Choice

- Best for: a consenting person's own face on every frame, GPU
- Not for: donor plates
- Instead: `video.face_replace`
- Costs: cpu on g4, start 45.0 s, 45.0 s per input_second (estimate), 24 GiB VRAM
- Limits: video is the clip (one shot, at most max_frames frames, default 300, never more than 900; A call without it is refused before any machine; a record that grants less, or was made for other files, is refused CONSENT_REQUIRED or CONSENT_MISMATCH before any weight is pulled or any m; wall 3600 s
- Model: FLUX.2 klein 4B
- Evidence (best_for, row): ops.py OPS['video.face_swap'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one four-step edit a frame; untimed until a machine holds the weights
- Evidence (limits, row): ops.py OPS['video.face_swap'] params and guidance
- Evidence (instead, row): ops.py OPS['video.face_replace'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Links

- uses [yunet-2023mar](../tool/yunet-2023mar.md) (`tool:yunet-2023mar`): ops.py row video.face_swap: its guidance names YuNet

## Linked from

- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [BFS (Best Face Swap) head-swap adapter for FLUX.2 klein](https://huggingface.co/Alissonerdx/BFS-Best-Face-Swap/blob/main/docs/flux-2-klein.md) · Reviewed 2026-12-13 · video.face_swap runs this adapter on every frame's cut with the page's own prompt and picture order: picture 1 the body, picture 2 the head.
  **Limit** · The adapter edits one still: its page shows no video use. Steadiness over a clip is our own averaging and is unmeasured on real footage. The page forbids public figures and people who have not consented.
- [FLUX.2 klein 4B model card and licence](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B) · Reviewed 2026-12-13 · video.face_swap's base editor; its licence file is the Apache License 2.0 and its pipeline is Flux2KleinPipeline.
  **Limit** · A four-step distilled editor of 15.98 GB with its text encoder: its speed and memory on a G4 are unmeasured here.
