# Lessons

These rules come from published work, the lead skill's own lessons and one proof run of the sister kind skill, not
yet from runs of this one. When a run fails for a reason this skill did not warn about, add one line: the rule, its
reason and the check that taught it.

## Rules

- Measure the final master only. Otherwise: every cut time moves when the master arrives.
- Let the music drive the cuts without cutting on every beat. Otherwise: nothing reads. Source: https://www.videomaker.com/article/c3/17048-rocking-out-with-a-music-video/
- Give each repeated section a matching look. Otherwise: the picture loses the song's structure. Source: https://www.videomaker.com/article/c3/17048-rocking-out-with-a-music-video/
- Judge cuts on the plain conform, before flash frames. Otherwise: `measure.cuts` counts each flash as a spurious cut.
- Copy the master's audio stream into the delivery. Otherwise: a re-encode changes its length or level.

## Proof run

14 Dec 2026, 12 s at 120 bpm, 1280x720 and 30 fps, followed stage by stage with the open engine run locally. The
master was written here (the lead skill's score-first route), so the beat map is exact by construction; boards were
drawn with librsvg in place of `svg.render`. Plan: 13 cuts, all on beats, both section changes on downbeats, shortest
shot 15 frames. `measure.cuts` pass at `tolerance_frames` 1; length 12.0 s, equal to the master; the delivered sound
nulls against the master at -240 dBFS (`sound.measure` with `reference`), so it is untouched; `media.verify` pass.
Not covered: `music.beats` and `music.sections` on a supplied song (not runnable on this Mac).

## From practitioners (read 14 Dec 2026; sources in SOURCES.md)

- Measure the song first; automatic section guesses are places to look, not answers.
- Never cut inside a sung word, and do not cut on every beat: chosen hits land chosen moves.
- Anchor shot times to beats or words, so a realignment moves the cuts with it.
- Deliver with the master mix, never a model's own track; measure stem offsets against the mix.
