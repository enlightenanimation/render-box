# Stage 8, `shoot`: the in-camera shoot

**For.** The shoot captures the finished effect in camera, with the setups `prelight` tested. It happens on a
stage; the harness keeps the take log. **Takes** the pre-light decisions and the manifest. **Hands to** `dailies`.

**Make (stage side).** Tracked camera and lens data recorded per take; content locked to the schedule; the take
log written: setup, take, content item, lens, tracking file, sync status, notes.

**Operations.** None on the stage itself; `media.probe` reads each take's file facts when it reaches storage.

**Check.** The take log has no blank field, and every take names its tracking file and sync status.

**The world holds** the take log.

**Usual failures.** A setup's lens differing from techvis; content changed on the day outside the agreed list;
missing tracking or sync for a take.

**Hosted:** waits for the frontier-first decision.

**Sources.** Studio: Netflix virtual production context (pre-light, who approves, what may change) and common
challenges (banding); Epic Virtual Production Field Guide (tracked lens data, hotspots near the wall). Practice: an
open frustum projection package (tracked camera field of view and offsets) for the simulated test. See
[../SOURCES.md](../SOURCES.md).
