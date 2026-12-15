# Lessons

These rules come from published practice and studio pages, not yet from runs of this pipeline. When a run fails for
a reason this skill did not warn about, add one line: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune at each release.

## Rules

- **Breakdowns typed apart from the script.** Anchor every breakdown and shot item to the script's scene, so a
  rewrite shows what moved. Source: https://github.com/opengateapp/opengate
- **Dailies before backups.** Make dailies only from verified copies; a card cleared early can lose a scene. Source:
  ARRI editorial workflow page; Netflix dailies best practices.
- **Clip names that repeat.** Check names across the whole show on the shoot day; a repeat breaks effects pulls and
  relinking months later. Source: Netflix dailies best practices.
- **Proxies that disagree with originals.** Keep reel name and source timecode identical on proxies, or the conform
  cannot relink. Source: ARRI conforming and editorial workflow pages.
- **Silent import failures.** Read back a log after exporting it to an editor; header or file-name mismatches fail
  without an error. Source: https://github.com/mengpeiwen18-del/OpenShotDesigner
- **Cleaning production sound in place.** Clean only copies for review; the mix works from untouched production
  files.
- **The conform's frame is not assumed.** `media.concat` defaults to a vertical 1080x1920 frame; a conform names
  `width`, `height` and `fps`, and each clip its `input`, `in_s` and `out_s`. Source: this skill's proof piece and
  the op's own description (14 Dec 2026).

## From practitioners (14 Dec 2026, see SOURCES.md)

- Brief and premise: A setting or theme posing as a premise; conflicting references.
- Script and story: Vague premise drafted anyway; passive protagonist; camera directions in a spec script.
- Breakdown, schedule, casting and locations: Missed implied elements, inconsistent set names, verbal location deals.
- Storyboard: Impossible lenses; boards ignored or stale after the scout.
- Previs: Polish before the sequence works.
- Principal photography: Wide-only lighting; sync drift found in the edit.
- Visual effects: No clean plate; lens change not recorded; graded plates sent out.
- Edit and conform: Sync by eye on one take; reel names mismatched.
- Voice, score, effects and mix: Level creep, temp-love score, sample peak read as true peak.
- Grade, master and deliver: Stale spec; fixing in the delivered file.
- Review and dailies: Wrong LUT on dailies; every note obeyed.
