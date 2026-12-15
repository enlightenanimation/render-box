# video.matte_refine

Render Box operation · `op:video.matte_refine`

Turns a hard matte of a clip into a soft one that keeps hair, fur and motion-blurred edges, with ViTMatte small (Hust Vision Lab, Apache-2.0, 0.10 GB) on a GPU machine.

- Source: ops.py (OPS['video.matte_refine'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: video.matte_refine, 发丝软抠像

## Guidance

Turns a hard matte of a clip into a soft one that keeps hair, fur and motion-blurred edges, with ViTMatte small (Hust Vision Lab, Apache-2.0, 0.10 GB) on a GPU machine. video is the clip, matte a grey clip of the same size and length where white is the subject (video.segment's out/matte.mp4). On every frame the matte's edge becomes an unknown band of band_px pixels to each side (default one sixtieth of the shorter side, at least 4), the model reads the frame and the band, pixels outside the band keep the hard matte, and the soft edge is averaged over steady_frames neighbouring frames (default 3; 1 turns it off). At most max_frames frames (default 300, never more than 900). Writes out/soft_matte.mp4 (white is the subject, no change of size) and out/report.json: soft_fraction, unknown_fraction and flicker (the matte's change between neighbouring frames inside the band, hard and soft). Give the soft matte and the fill to video.alpha for the cut-out. A hair the hard matte misses by more than band_px stays missed: raise band_px. The weights are not in the image: a machine pulls them the first time (0.10 GB), and a service that has not mirrored them answers WEIGHTS_NOT_MIRRORED. Built and tested with a stand-in model only: no real matte has run, and its speed is unmeasured. This image's default video is H.264 (x264) with AAC in MP4. State: files. A file selected for reuse as a source asset is taken whole, never merged. Best for soft hair and fur edges from a hard matte. Not for finding the matte: use video.remove_background.

## Choice

- Best for: soft hair and fur edges from a hard matte
- Not for: finding the matte
- Instead: `video.remove_background`
- Costs: cpu on g4, l4, start 45.0 s, 8.0 s per input_second (estimate), 8 GiB VRAM
- Limits: At most max_frames frames (default 300, never more than 900); wall 3600 s
- Model: ViTMatte small
- Evidence (best_for, row): ops.py OPS['video.matte_refine'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one pass of the matting model a frame; untimed until a machine holds the weights
- Evidence (limits, row): ops.py OPS['video.matte_refine'] params and guidance
- Evidence (instead, row): ops.py OPS['video.remove_background'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Linked from

- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio-plate-matchmove](../skill/render-studio-plate-matchmove.md) (`skill:render-studio-plate-matchmove`) uses this
- [render-studio-virtual-production](../skill/render-studio-virtual-production.md) (`skill:render-studio-virtual-production`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Yao et al., ViTMatte: boosting image matting with pretrained plain vision transformers](https://huggingface.co/hustvl/vitmatte-small-composition-1k) · Reviewed 2026-12-13 · video.matte_refine reads each frame and its trimap with ViTMatte small through transformers' VitMatteForImageMatting; the model card states Apache-2.0.
  **Limit** · Trained on composited stills (Composition-1k) with a trimap a person drew; here the trimap is a band around a segmenter's hard edge and each frame is read alone, so steadiness comes from averaging neighbours inside the band. No real run has measured it.
