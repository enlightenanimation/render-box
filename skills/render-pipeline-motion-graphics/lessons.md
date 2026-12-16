# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails
for a reason this skill did not warn about, add one line: the rule, its reason and the check that taught it.

## Rules

- Design the end frame first. Otherwise: a piece that has nowhere to land. Source: https://www.schoolofmotion.com/blog/5-step-blueprint-motion-designers-use
- Ease every start and stop. Otherwise: constant-speed motion that feels mechanical. Source: https://easings.net/
- Fix pacing in the animatic, not in the animation. Otherwise: re-animating whole scenes to move a cut.
- Build transitions inside the timeline source. Otherwise: effects on the finished file hide cuts from `measure.cuts`.
- Re-lay type for each aspect ratio from the source. Otherwise: a cropped vertical version with type cut at the edges.
- Give `measure.cuts` the hard cuts only; a match cut whose frames agree on both sides is listed with the dissolves. Otherwise: a planned cut reported missing (proof run, 14 Dec 2026: C01 found 1 of 2).
- End a whoosh before the hit it leads into. Otherwise: the rising noise hides the hit's onset from `sound.measure` (proof run, 14 Dec 2026: one landing hit missed until the whoosh ended 0.1 s early).
- Never place a measured hit on the first frame. Otherwise: its onset cannot be found (proof run, 14 Dec 2026: cue at 0.0 missed).

## Proof run

14 Dec 2026, 12 s at 1280x720 and 30 fps, followed stage by stage with the open engine run locally (librosa-free
operations only; the end frame drawn with librsvg in place of `svg.render`): style frame `measure.layout` pass,
`measure.cuts` pass on the hard cuts, `sound.measure` pass (landing onsets, -14 LUFS, true peak), `media.verify` pass.

## From practitioners (read 14 Dec 2026; sources in SOURCES.md)

- Lock the script as its own approval before style frames; a change after the voice is recorded costs a re-record.
- Effects are for the few moments that matter: a whoosh and tick on every move is the most common complaint.
- Entrances 200 to 500 ms, exits faster, groups staggered 40 to 80 ms, then 100 to 200 ms of stillness.
- Other aspect ratios are re-laid out and checked on their own contact sheet, never cropped from one master.
- Loudness targets differ between sources (-14 and -16 LUFS); take the target of the platform being delivered to.
