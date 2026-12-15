# Worked source: Seamless loop and generative artwork, smallest useful version

Written, not run. One fragment shader whose only use of time is a point on a circle, so the loop closes by construction; 6 seconds, 1080x1080, seed 1.

World files: `loop.frag`, and `settings.json` (`{"seed": 1, "loop_s": 6, "fps": 30, "size": 1080}`) kept beside the output.

Calls in order:
1. `glsl.render` with `shader: loop.frag`, `still: true`, `width: 1080`, `height: 1080`: judge the still first.
2. `glsl.render` with `shader: loop.frag`, `width: 1080`, `height: 1080`, `fps: 30`, `seconds: 6`: the loop, `out/shader.mp4`.
3. `glsl.render` again with `seconds: 6.0334` (one extra frame), then `video.frames` with `video` that file, `times: [0, 6.0]`, `format: png` to pull frame 0 and frame 180 from it.
4. `measure.visual` with `candidate: [frame 180]`, `reference: [frame 0]`, `expect: same`, `width: 640`, `height: 640`.
5. `media.transcode` with `container: gif`, `width: 540`, `fps: 20` for the GIF; and `container: webm`.

The three checks: the wrap frame equals the first (`measure.visual`, SSIM at least 0.99 after H.264); two renders of the same file give the same first frame (`measure.visual`, `expect: same`); the GIF is under 8 MB (`media.verify` or the file size in the result).

Unverified:
- `video.frames` takes `times` in seconds (read from its row); that 6.0 s lands exactly on frame 180 and not 179 is not confirmed.
- H.264 compression makes "equal" approximate; a lossless compare needs PNG stills, which `glsl.render` writes only at t = 0 (`still`).
- 16 noise lookups a sample, 4 octaves, 5 fields: about 320 hashes a pixel on a CPU renderer; if slow, drop to 3 octaves.
