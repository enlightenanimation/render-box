# Preserve a filmed portrait with MODNet on the CPU sandbox

Separate the original hair, clothes and outline from the background. This optional recipe uses the existing
`sandbox.run` operation. Supply the [pinned weights and approved frames](../render-box-identity/portrait_matte.md).
The checkpoint is absent from the default image. The helper makes no network call, quote or job.
The hosted recipe has no measured end-to-end timing. For already installed alternatives, see the
[cutout guide](SKILL.md) and use `video.segment` for tracking a selected subject.

Use an approved still or a flat directory of up to 24 numbered frames per call. The limit leaves room for
both outputs per frame and a report. Remove private metadata before approval. The packer copies the approved
bytes exactly, including any embedded metadata. Use a trusted checkout with both skills present.
From the checkout root, prepare the local rights form.

```sh
python3 -B skills/render-box-cutout-inpaint/portrait_pack.py --project film07 --input frames > rights.json
```

Document approval for the edit and for processing the material on the intended host. Put the document
reference in `document`. Confirm each right and disclosure explicitly. Keep this form private. A local-only
approval cannot authorize the sandbox. Add `--measure` at both steps for one first pass and three warm
passes with the same model session. These cover the whole supplied sequence, including PNG output.

```sh
python3 -B skills/render-box-cutout-inpaint/portrait_pack.py --project film07 --input frames \
  --model model.onnx --consent rights.json --out prepared
```

Inspect `prepared/plan.json` and `prepared/checksums.json`. Review the script and verify input hashes before use.
The package contains private media and a copy of your model. Keep it out of public source control.
Only transfer the files from `prepared/inputs/` after permission. The project name and rights document stay local.

1. On SuperDirector, use `render_ops` for `sandbox.run`, search `render_docs` for `portrait_pack.py`, then read
   `skills/render-box-cutout-inpaint/SKILL.md` with the path alone. Confirm `sandbox.run` in `skill_ops`.
2. Upload each input to a fresh folder with `fs_upload`. Complete block uploads with `fs_upload_complete`.
   Match sizes and SHA-256 digests. Update only the storage paths in the plan to the uploaded files.
3. Use the correct canvas and current operation version with the plan, supplying the returned `skillReceipt`
   separately when quoting and starting the exact approved call. Check cost and get execution approval first.
   A 300-second wall is an upper bound, not a speed estimate. Reduce the batch for longer work.
4. On a self-hosted engine, use its upload slots, call schema and skill receipt instead. The Bash entry needs
   `/opt/tools/ml/bin/python` with NumPy, Pillow and ONNX Runtime. It runs offline with CPU inference.
5. Collect `out/portrait/review.json`, `matte/` and `rgba/`. Inspect each edge over contrasting backgrounds
   and in motion. Check for flat masks, gaps around fingers, lost hair, motion blur and flicker.
   Keep the source frame rate and untouched audio. Every frame is inferred independently.
