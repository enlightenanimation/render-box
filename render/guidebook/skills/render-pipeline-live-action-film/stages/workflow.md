# Stage 2, `workflow`: agree the picture and sound path before shooting

**For.** Every department that touches footage agrees capture format, resolution, framing, frame rate, data and
colour, and proves it with test footage. **Takes** the schedule and shot cards. **Hands to** the shoot and
`dailies-<day>`.

**Make** `workflow.json`, the memo:
- camera, sensor mode, resolution, frame rate, framing lines (a framing chart is filmed in technical prep);
- the dailies look: the camera's log-to-display transform and any show look as a `.cube` or CDL, and whether the
  dailies operator applies CDLs, LUTs or both;
- clip naming and timecode rules, sound sample rate and timecode, slate practice;
- the copy and check rule for cards, and who clears them;
- editorial proxy format (size, codec, burn-ins on proxies only) and the delivery's loudness target.

**Operations.** `color.ocio_lut` to bake the dailies transform (`config`, `transform`); `video.grade` to apply it to
test footage; `media.probe` and `media.verify` on test files; `measure.grade` to read the look's scopes.

**Check.** Test footage from the real camera goes through the whole dailies path (copy, transform, proxy, sync) and
the proxies match the memo: size, rate, look within `max_delta_e` 2 (this skill's starting limit, not a sourced number; the show may set its own) of the approved test frame (`measure.visual`),
timecode preserved.

**The world holds** the memo and the transforms.

**Usual failures.** Poorly planned dailies causing delays and cost on set and in post; a look made on set that the
dailies tool cannot reproduce; framing lines nobody filmed.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I bake a camera log-to-display transform to a cube?"

**Sources.** Studio: Netflix dailies best practices (workflow meeting, memo, test footage through dailies, framing
chart, who applies CDLs or LUTs). Practice: ARRI editorial workflow page (log footage looks flat; a 3D LUT to Rec
709 is applied in dailies). See [../SOURCES.md](../SOURCES.md).
