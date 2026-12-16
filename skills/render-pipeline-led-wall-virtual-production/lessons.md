# Lessons

These rules come from published practice and studio pages, not yet from runs of this pipeline. When a run fails for
a reason this skill did not warn about, add one line: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune at each release.

## Rules

- **Testing frame rate late.** Measure frame time at the wall's input size during the art department, not on the
  stage. Source: Unreal in-camera VFX best practices.
- **Calibrating a cold wall.** Warm panels and camera before the patch capture; a cold capture gives a wrong fit
  that no analysis repairs. Source: https://github.com/Netflix/OpenVPCal
- **Setting exposure with shutter or rate.** Change aperture or light, keep shutter and rate as shot, or the
  calibration no longer describes the shoot. Source: https://github.com/Netflix/OpenVPCal
- **Applying the correction twice.** Write in the manifest whether the transform is in the file or in the player.
  Source: Netflix on-set infrastructure (round-trip checks for mismatched colour spaces).
- **Judging moire on a proxy.** Check moire at full resolution on the wall region; a downscale hides it. Source:
  Netflix common challenges.
- **Calling a document a done stage.** A pre-light plan or take log template is not a pre-light or a shoot; report
  stage-side steps only from what the crew recorded.
- **A pull-back can leave the wall at the bottom.** With a Super 35 sensor and a 35 mm lens at 1.6 m, a pull-back
  from 4.5 m to 5.3 m put the footprint below the wall's margin; at 2.2 m it stayed inside on every frame. Run the
  frustum check per frame, not per setup. Source: this skill's proof piece (14 Dec 2026).

## From practitioners (14 Dec 2026, see SOURCES.md)

- Scope and kickoff: Booking a wall for shots that need late changes, extreme angles or a sharp wall.
- Virtual art department: Judging frame rate in the editor on an easy view.
- Previs: Impossible lenses; ignoring previs on the day; not updating after the scout.
- Techvis: Previs without measurements; no overscan for latency and lens breathing.
- Wall content: Late art changes; detail that shimmers on the panel; node divergence.
- Colour calibration and wall tests: Colour transform applied to patches; cold wall or camera; trusting pitch charts.
- Content ingest and stage setup: Timing errors read as calibration errors; stale lens file.
- Pre-light run-through: First time the look, lens and content meet is the shoot day.
- In-camera capture: Parallax swim, tearing, seams, sharp panel.
- Dailies and fix list: Lost metadata; no fallback plate.
- Edit and conform: Reel names that do not match; unlabelled fallbacks.
- Grade, master and deliver: Fixing in the delivered file; grading a flat LUT over mismatched shots.
