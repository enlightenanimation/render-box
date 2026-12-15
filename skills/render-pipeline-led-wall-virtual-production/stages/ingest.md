# Stage 6, `ingest`: content in shooting order, ready to play

**For.** Stage every item in the order it is shot, to the agreed codec and names, passed through the calibration
once, and proven to play at rate. **Takes** environments or plates, the calibration transform, the shooting order.
**Hands to** `prelight`.

**Make.**
- `manifest.json`: one row an item: name, setup, sequence position, codec, size, rate, colour path, notes such as
  "intentionally flopped" or "no LUT", and the measured play or frame time.
- Played items (plates, pre-rendered environments) encoded to the playback codec at the processor's input size.
- Real-time items: the scene and its performance figure from `vad`, re-measured with the final content.

**Operations.** `media.transcode` (`width`, `height`, `fps`, `container`) for played items; `video.grade` with the
calibration cube when the transform is baked into played media rather than applied by the player (write which in
the manifest, never both); `media.verify` per file; `media.probe`.

**Check.** Every item: codec, size, rate and name as the manifest says (`media.verify`); colour path applied exactly
once; real-time items within the frame budget; the order matches the schedule.

**The world holds** the manifest and the encode calls.

**Usual failures.** The calibration applied twice (in the file and in the player); a flopped plate nobody noted; an
item at camera size rescaled by the processor; content that passed in `vad` but failed once final.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I change a file's size, rate and codec?" "How do I apply a LUT to a clip?"

**Sources.** Studio: Netflix virtual production context (agreed codec and naming, notes, performance check against
the schedule) and on-set infrastructure (players, render nodes and processors synchronised). See
[../SOURCES.md](../SOURCES.md).
