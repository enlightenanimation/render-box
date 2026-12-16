# Stage 9, `dailies`: find the faults before the next day

**For.** Check the day's takes for wall artefacts and decide, per fault, whether tomorrow's setup or post fixes it.
**Takes** the day's takes and the take log. **Hands to** the next shoot day, or `render-pipeline-vfx-shot` for fixes
that go to post.

**Make** `dailies/<day>.json`: per take, the faults found (moire, banding, hotspot, colour shift, sync tear, wall
edge in frame), the frames, the likely cause, and the fix's owner (content, stage, post).

**Operations.** `media.evidence` to read each take's frames and cuts; `video.frames` with `sheet` per take;
`measure.grade` for scopes and banding signs on flat areas; `sandbox.run` for a frequency check of moire on the
wall region; `video.grade_match` against the approved pre-light frame to measure a colour shift.

**Check.** Every take in the log is checked; every fault has a cause and an owner; fixes for post are written as
shots for `render-pipeline-vfx-shot`'s breakdown.

**The world holds** the day's report and the check scripts.

**Usual failures.** Faults found weeks later in post; moire judged on a downscaled proxy where it cannot show.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I read a picture's scopes?" "How do I sample frames from many clips as sheets?"

**Sources.** Studio: Netflix virtual production context (supervisor checks dailies after wrap; fixes go to post or
tomorrow) and common challenges (moire, banding causes). See [../SOURCES.md](../SOURCES.md).
