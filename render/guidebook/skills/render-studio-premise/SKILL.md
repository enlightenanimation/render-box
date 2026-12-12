---
name: render-studio-premise
description: Write and lock the premise of a studio film: 3 to 5 independent one-line premises, the ending image first, and a beats.json saying what each beat shows, sounds like and withholds, then a pairwise lock vote. Load it after the brief passes, or when a later gate bounces to the premise.
---

# Stage 1: premise (lock)

**Stage 1, id `premise`.** From `render-studio-brief` (a passing brief); hands to `render-studio-story-bible`.

The premise is one line, one turn and one ending image. Everything later is priced against it, so it is the cheapest
place to fix a weak film. Read `render-studio` for the order and `render-studio-gates` for how votes run.

**Owner rule: frames are film, not slides.** No cards, panels, bullet lists, captions-as-content or web-page chrome on
a frame; picture and sound carry the story. So every beat names what is seen and heard; a beat carried only by
dialogue or by words on screen fails.

## Inputs

- `brief.json` with a passing gate: `runtime_s`, `shot_cap`, `spoken_share_max`, `content_type`.
- `hook_deadline_s` from `content/<content_type>.md` in `render-studio-script`: the same number `script.hook` uses.
- This skill's `lessons.md`, and `cliches.md` in this folder only when the central element is an AI
  (`slots.element_kind: "ai"`, which the bible later copies as that character's `kind`).

## Writes

- `premise.json` (`studio.premise.v1`, see `premise.template.json`): logline, the slot sentence, the belief that drives
  it, the most economical telling, the hook question and `hook_lands_s` (when its image and sound have posed it), the
  remove-the-element answer, `cliche_hits` and `cliche_answers`, `spoken_words_planned`.
- `ending_image.md`: the last 10% of the film as a picture and a sound, in under 60 words. Never a line of dialogue.
- `beats.json` (`studio.beats.v1`, see `beats.template.json`): one entry per beat with `at_s`, `end_s`, `shots`, a
  one-sentence beat, `why`, `seen`, `heard`, `withheld` and `carrier` (composition, performance, prop, light, sound or
  cut). Exactly one beat has `turn: true`; the first has `hook: true`; the last has `answers_hook: true`.
- `premises/p<k>/` for every candidate while it is judged; the winner's three files are copied to the world root,
  the losers stay for the record.

## Beats by runtime

| Runtime | Structure | Beats | Turn at |
|---|---|---|---|
| up to 20 s | setup, turn, button | 3 | 55 to 75% |
| 21 to 45 s | story spine or kishotenketsu | 4 | 55 to 75% |
| 46 to 120 s | kishotenketsu (ki, sho, ten, ketsu) or a 5 to 6 beat spine | 5 to 6 | 55 to 75% |
| 2 to 3 min | spine | 6 to 8 | 55 to 75% |
| 3 to 10 min | spine; one beat per 60 to 90 s | 6 to 9 | 55 to 75% |
| 10 to 20 min | spine with a re-hook every few minutes | 8 to 12 | 55 to 75% |

Bands are inclusive at their top (20, 45, 120, 180, 600, 1200 s). Over 3 min the read-aloud limit is 60 s. When the
turn is a change of perspective rather than a fight (most person-and-AI films), use kishotenketsu: it needs no villain.

## Loop

1. **Ending first.** Write `ending_image.md` before any beat: what the frame holds, where the light comes from, what
   is heard. A beat list is written backwards from it.
2. **Fan out.** Start 3 to 5 writers in separate calls. Each sees only `brief.json`, this skill and (for an AI)
   `cliches.md`, never another writer's draft (writers who see each other converge). Each returns `premise.json`,
   `ending_image.md` and `beats.json`. Use the slot sentence: "[A subject with a flaw or need] and [the brief's
   central element, which can only do one thing] [do X] until [turn], so [change]." The element is whatever the brief
   turns on: an AI, a product, a process, a place.
3. **Measure.** Write `check_premise.py` into the world as `pipeline/checks/check_premise.py` and run one call with
   one item per candidate: `call_start {op: "sandbox.run", world: {id}, params: {runtime: "python", entry:
   "pipeline/checks/check_premise.py", argv: ["premises/p1", "--hook-deadline-s", "8"]}, items: [{argv: [...]}]}`.
   Each writes `out/report.json` (`studio.report.v1`, kind `premise`). Drop a candidate that fails a check, or send it
   back to its writer once with the failing ids.
4. **Critique, then revise alone.** One skeptic call per surviving candidate lists its cliche hits (from `cliches.md`
   for an AI, otherwise the 3 commonest of this content type), its weakest beat, and whether the remove-the-element
   answer holds. Each writer revises its own draft against that list, independently.
5. **Vote.** Hand the survivors to the gate below. A revision counts only if it beats its own previous version pairwise
   in both orders; after 2 revisions that do not win (`max_retries=2`), stop and escalate.
6. **Regenerate the losers.** If fewer than 3 candidates survive, start new writers until 3 do: the lock compares the
   leader against 2 alternatives.

## Checks

- `premise.read_aloud`: the beat sentences together read in under 30 s at 2.5 words a second (at most 74 words; 60 s
  over a 3 min runtime).
- `premise.beats`: the beat count fits the table; every beat has a one-sentence `why`; the sum of `shots` is at most
  `brief.shot_cap`; `at_s` and `end_s` tile 0 to `runtime_s` with no gap or overlap.
- `premise.turn`: exactly one `turn`, with `at_s / runtime_s` between 0.55 and 0.75.
- `premise.hook`: the first beat has `hook: true` at 0 s; `hook_lands_s` falls inside it and by `hook_deadline_s`;
  the last beat has `answers_hook: true`; `ending_image.md` is 1 to 59 words and quotes no line. Whether it answers
  `hook_question` is the voters' call.
- `premise.carrier`: every beat has non-empty `seen` and `heard` and a carrier from the list; none is carried by
  dialogue or on-screen words alone.
- `premise.cliche`: every entry of `cliche_hits` has an answer of 6 or more words in `cliche_answers` that does not
  just repeat it (whether it changes what is on screen is the skeptic's call).
- `premise.spoken`: `spoken_words_planned ÷ 2.5 ÷ runtime_s` is at most `brief.spoken_share_max`.

## Gate (lock)

- **Numbers first:** all seven checks pass, or the candidate never reaches a voter.
- **Shown:** each candidate's `premise.json`, `ending_image.md` and `beats.json` as text, names of writers removed.
- **Voters:** 3, from 3 model families, none the family that wrote the drafts. Two ballot plans, since
  `plan_ballots` takes one `mode` each. Plan 1, `mode: "pairwise"`: the leader against each of the 2 alternatives,
  in both orders (A/B then B/A). Plan 2, `mode: "rubric"`, `lock: true`, on the leader alone, 1 to 5 with written
  anchors: `clarity`, `originality`, `stake`, `ending_image`, `remove_test` (remove the central element: the story
  must fall apart).
- **Pass:** both plans pass. Pairwise: the leader wins both pairs in both orders for all 3 voters; a split order is
  a tie, and a tie is no win. Rubric: every voter scores every criterion 4 or more.
- **On fail:** the fix note says which criterion and which beat. Revise the leader (step 4) or promote the alternative
  that won. Two rounds with no majority escalate to the owner with the vote table.

Model judges are weak on surprise and suspense. A pass means the premise is clear and complete, not that it is good;
the owner sees it again at the animatic.

## Worked example: *Out of Tune* (75 s, cap 22 shots)

Leader `p1`: a piano teacher and the flat's AI that can only run the humidifier and a speaker light (see the
templates; `element_kind: "ai"`, so `cliches.md` applies). Five beats, 63 words: 25.2 s read aloud, under 30. Shots 4
+ 5 + 4 + 5 + 4 = 22, at the cap. The turn, the power cut, starts at 45 s: 45 / 75 = 0.60. The hook lands at 6 s, when
the lid closes on the sour note, inside b1 and under `short-drama`'s 8 s; the last beat answers it. `premise.cliche`
hit "glowing orb": the answer moves the light onto a real speaker grille, amber, never floating.
`spoken_words_planned` 3 is 1.2 s, a spoken share of 0.016. In round 1 one voter preferred `p1` over `p3` in one order
and `p3` in the other: a tie, so the lock failed. The writer of `p1` sharpened the turn from "the tuner finds wet
felt" to the power cut; round 2 won all 3 voters in both orders, and the rubric plan passed with medians 5, 4, 4, 5,
5.

## Do not

- Do not let writers debate or read each other's drafts before the vote.
- Do not reveal the central element as a surprise or explain what it "is"; the turn changes what we understand it did.
- Do not write the hook as a claim or a caption: it is an image and a sound that raise a question.
- Do not lock a premise whose voter wrote it: the generator's family never judges its own work.
