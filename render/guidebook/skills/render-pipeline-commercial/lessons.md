# Lessons

These rules come from published work and the lead skill's lessons, not yet from runs of this skill. When a run fails
for a reason this skill did not warn about, add one line: the rule, its reason and the check that taught it.

## Rules

- Show the brand or product in the opening seconds and keep it present. Otherwise: brand only at the end. Source: https://support.google.com/google-ads/answer/14783551
- Keep one message in simple words. Otherwise: an ad that says too much. Source: https://support.google.com/google-ads/answer/14783551
- Make the call to action on screen and in voice. Otherwise: viewers with the sound off miss it. Source: https://support.google.com/google-ads/answer/14783551
- In a vertical placement, state the offer within 3 seconds and keep supers in the safe zone. Source: https://ads.tiktok.com/resources/help/article/creative-best-practices?lang=en
- Write each cutdown from its own script. Otherwise: a trimmed hero that no longer tells its story.
- Check every super against the claim sheet before the mix. Otherwise: a wrong price found after delivery.

## Proof run

14 Dec 2026, a 15 s hero (problem, product, pack shot) and a 6 s cutdown written as its own script, 1280x720 at
30 fps, followed stage by stage with the open engine run locally; boards drawn with librsvg in place of `svg.render`.
Supers: `measure.layout` pass on all three frames, words equal to the facts file. Both versions: `measure.cuts` pass,
pack shot held 4 s and 3.5 s, `mix.build` broadcast profile at -23 LUFS and `sound.measure` pass, `media.verify` pass.
Not judged: the pack shot's colour against the brand swatch (`measure.grade` was read, no limit set) and a voice
line check (no speech model on this Mac).

## From practitioners (read 14 Dec 2026; sources in SOURCES.md)

- A picture is a claim: no before-and-after body shots or glow effects; numbers only from the label or the client.
- Leave screens, labels, prices and legal text blank in generated shots and composite the real assets.
- Cut-downs come only from existing scene ids; a 15 s is hook, one proof, call to action.
- Vary one thing per version round; judge versions against each other, never against an invented benchmark.
- Set the spec's channel layout before the cut, and price music and its broadcast licence as its own line.
