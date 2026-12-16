# sound.spatial

Render Box operation · `op:sound.spatial`

Places sounds around a listener and renders them for headphones (binaural) and as first-order ambisonics (foa: AmbiX, ACN order W Y Z X, SN3D).

- Source: ops.py (OPS['sound.spatial'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: ambisonics, binaural mix, sound.spatial, spatial audio, 空间音频

## Guidance

Places sounds around a listener and renders them for headphones (binaural) and as first-order ambisonics (foa: AmbiX, ACN order W Y Z X, SN3D). spatial is a .spatial.json: {sources: [{id, audio (an input), start_s, gain_db, subject | keys: [{t, location: [x, y, z]}], offset}], listener: {keys: [{t, location, look_at}]}, shot, fps (default 24), duration_s}. dump is previs.render's out/dump.json: with it the shot's camera is the listener (unless listener is given) and a source's subject follows that figure's head; t counts from the shot's first frame. Distance delays (so Doppler follows) and attenuates (1/d past 1 m). hrtf model (default): a spherical head, Woodworth's interaural delay and Brown and Duda's head shadow, no front-back cue; sadie_kemar: the image's SADIE II KEMAR set (Apache-2.0, University of York), nearest measured pair a block, crossfaded; sofa: an open HRTF set you send as params.sofa (check its licence: CC0, MIT, Apache or CC-BY with credit). format binaural (default), foa or both. Writes out/spatial/binaural.wav and/or out/spatial/foa.wav (24-bit, trimmed to -1 dBFS if the sum is over) and out/metrics.json, each source checked on its own render: blockers ild_direction (the louder ear is the source's side, 90% of its lateral blocks), foa_direction_deg (the ambisonic intensity points within 15 degrees of the path), sample peak; warnings itd_direction, a trim over 6 dB, a path faster than 60 m/s (a jump or a cut), a source held past its last key. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for binaural and ambisonic placement. Not for stereo mixing: use mix.build.

## Choice

- Best for: binaural and ambisonic placement
- Not for: stereo mixing
- Instead: `mix.build`
- Costs: cpu on cpu, start 45.0 s, 0.05 s per input_second (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['sound.spatial'] guidance
- Evidence (costs, estimate): design estimate: per source, fractional-delay reads and two fixed first-order filters a sample, or a block convolution with a measured pair
- Evidence (limits, row): ops.py OPS['sound.spatial'] params and guidance
- Evidence (instead, row): ops.py OPS['mix.build'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row sound.spatial: writes out/metrics.json

## Linked from

- [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [Photoreal 3D](../style/photoreal-3d.md) (`style:photoreal-3d`) uses this
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`) uses this
- [Stereo anaglyph 3D](../style/stereo-anaglyph-3d.md) (`style:stereo-anaglyph-3d`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [RFC 8486 Ambisonic channel conventions](https://www.rfc-editor.org/rfc/rfc8486.html#section-3.1) · Reviewed 2026-12-12 · sound.spatial writes first-order Ambisonics in W, Y, Z, X order. Use the RFC’s ACN and SN3D conventions to check channel order and normalization with isolated source directions.
  **Limit** · The RFC covers Ogg Opus mappings. The worker’s four-channel audio, distance model and binaural path need separate checks. No Opus encoding is implied.
- [University of York SADIE II database, D2 HRIR SOFA archive](https://zenodo.org/records/12092466) · Reviewed 2026-12-12 · sound.spatial offers a measured sadie_kemar option. The database lists the D2 head-related impulse responses in SOFA format. Compare the selected 48 kHz response and ear orientation to the dataset.
  **Limit** · The default uses a spherical head model. The D2 archive does not establish a particular listener’s localization accuracy or verify the worker’s interpolation.
