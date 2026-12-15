# Lessons

These rules come from published work and the lead skills' lessons, not yet from runs of this skill. When a run fails
for a reason this skill did not warn about, add one line: the rule, its reason and the check that taught it.

## Rules

- Decide the one idea the viewer must repeat before writing. Otherwise: nobody knows what the piece must say. Source: https://moonb.io/blog/how-to-make-an-explainer-video
- Lock the voice before animating. Otherwise: every scene is re-timed when the read changes. Source: https://moonb.io/blog/how-to-make-an-explainer-video
- Write picture beside voice in two columns. Otherwise: scenes that do not match the line they sit under. Source: https://boords.com/video-script-template/explainer
- Reveal a chart whole, then its parts, with direct labels and no legend. Otherwise: the viewer reads axes instead of the finding. Source: https://onlinejournalismblog.com/2026/06/23/showing-charts-on-video-here-are-two-essential-techniques-to-make-them-effective/
- Trace each charted figure to a named source and how it was collected. Source: https://trailhead.salesforce.com/content/learn/modules/recognizing-misleading-charts/question-the-data
- Run the fact check on the final cut as well as the script. Otherwise: a caption or chart changed in the edit goes out unchecked.
- Give `measure.cuts` only changes of the whole picture. A reveal (one bar, one label) or a scene change on a shared plain ground is too small a change to be read as a cut: check it with `video.frames` either side. Otherwise: planned cuts reported missing (proof run, 14 Dec 2026: 6 of 7 reveals unseen by `measure.cuts`).
- Ask `video.frames` for frame n with a time a millisecond under n / fps. It returns the first frame that starts at or after the time, so a mid-frame time gives the next frame and a correct reveal reads as unchanged (farm proof, 14 Dec 2026: all six reveals read as no change).

## Proof run

14 Dec 2026, a 10.3 s explainer of the Fibonacci rule (its only source is the definition, so every figure checks),
1280x720 at 30 fps, followed stage by stage with the open engine run locally. Stand-ins: narration recorded with the
Mac's own speech voice, one take a line, in place of a supplied recording; boards drawn with librsvg in place of
`svg.render`. `measure.chart_truth` pass; `measure.layout` pass at every reveal; the one hard cut found by
`measure.cuts`; all six reveals within one frame of their line times by mid-frame `video.frames` samples; the
streaming mix at -16 LUFS with music ducked under the narration, `sound.measure` pass; `media.verify` pass.
Not run: `audio.line_check` and `audio.align` (no speech models on this Mac).

## From practitioners (read 14 Dec 2026; sources in SOURCES.md)

- Keep a facts file with a status per fact; the ending keeps confirmed apart from unconfirmed.
- Never clone a real person's voice; re-voice only the line that failed.
- Generated archive pictures carry no readable text; facts are lettered in code on real objects.
- Without licensable archive, use documents, maps, places as they are today, or silhouettes.
- Shorten montages and cut the music down rather than stretch pictures to fit it.
