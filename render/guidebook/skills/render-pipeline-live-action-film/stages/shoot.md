# Stage 3, `shoot-<day>`: protect the originals and log every take

**For.** Picture and sound are captured on set; this stage keeps the image path consistent, copies and verifies
every card before it is cleared, and logs every take so later stages can find it. **Takes** the call sheet, the
shot cards and the workflow memo. **Hands to** `dailies-<day>`.

**Make.**
- The data log: each card's name, the two (or more) copies, file count and size, a checksum of each file, the time
  verified, and who cleared the card.
- The take log: scene, setup (shot card id), take, camera roll and clip, sound roll and file, source timecode in and
  out, circled or not, script supervisor's note (continuity, lines changed).
- Camera, sound and QC reports gathered with the day.

**Operations.** `media.probe` on each clip for facts; `media.verify` for a full decode and hash; `sandbox.run` to
compare checksums between copies and find repeated clip names across the show.

**Check.** Every card has two verified copies with matching checksums before it is cleared; no clip name repeats
anywhere in the show; every take in the log points to a file that exists in both copies.

**The world holds** the data log, the take log and the check scripts; footage lives in its copies.

**Usual failures.** Unclear data management losing whole scenes or audio; repeated file names breaking effects
pulls and colour later; a card cleared before its second copy was checked.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I check a file fully decodes and get its hash?"

**Sources.** Studio: Netflix dailies best practices (originals, reports, copy and check before clearing, repeated
names) and on-set imaging and data roles. Practice: an open planning suite whose continuity log exports to an
editor by header and file name, failing silently when either is wrong. See [../SOURCES.md](../SOURCES.md).
