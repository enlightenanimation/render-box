# Stage 4, `dailies-<day>`: the day's picture and sound, checked and ready to cut

**For.** Process each day for editorial and review: synced sound, the dailies look, proxies, and a report of what is
wrong while the crew can still reshoot. **Takes** the verified copies, the take log, the framing chart, the memo.
**Hands to** `edit-r<n>` (proxies) and the next shoot day (the report).

**Make.**
- Synced takes: production sound placed on picture by slate or timecode; where neither holds, by the spoken words.
- Editorial proxies at the memo's size and codec, with the dailies look; review proxies for the director.
- The day's report: per take, picture faults (focus, exposure, flicker, framing), sound faults (noise, clipping,
  drop-outs), sync offset, and anything the edit must know.

**Operations.** `video.grade` with the dailies cube; `media.transcode` for proxies; `audio.align` (`audio`,
`text`) to sync by words against the script's lines (`audio.transcribe` only for improvised lines); `audio.measure` for levels; `audio.clean` only
on review copies, never on the production files; `measure.grade` and `video.frames` with `sheet` per take;
`media.verify` on every proxy.

**Check.** Technical check on every circled take: proxy frame count and timecode equal the original's, sync within
one frame, look applied once; the report lists every fault with take and time; delivered within 12 hours of wrap
unless the memo says otherwise.

**The world holds** the sync and proxy calls and the report; proxies live in editorial storage.

**Usual failures.** A look from set that will not reproduce; dailies made before the backups exist; proxies whose
reel name or timecode differs from the original, which later stops relinking.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I place known words on a voice recording?" "How do I measure loudness over a window?"

**Sources.** Studio: Netflix dailies best practices (inputs, outputs, calibrated technical check, 12 hours after
wrap, secondary colour risk). Practice: ARRI editorial workflow page (dailies only after several backups; proxies
and originals must agree on timecode and reel name). See [../SOURCES.md](../SOURCES.md).
