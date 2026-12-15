---
name: render-studio-script
description: Write, time and lock the script for a studio film (stage 3), as Fountain or a two-column A/V table with a JSON sidecar, using one rule file per content type; load it after the premise and story bible pass and before any shot card is written.
---

# Script stage (stage 3, a lock)

**Stage 3, id `script`.** From `render-studio-story-bible`; hands to `render-studio-score-sound` (theme and tempo).

The script turns the locked premise and bible into what the camera sees and the microphone hears, beat by beat, with
every spoken word timed. Shot cards, boards, voice and the score are compiled from it, so a vague script makes every
later stage guess. It is a lock: 3 of 3 voters must pass it.

**Owner rule: frames are film, not slides.** No cards, panels, bullet lists, captions-as-content or web-page chrome on a
frame; picture and sound carry the story. The script is where this is won or lost, because storyboards inherit it. Write
every beat as action and sound. Text may appear only as a lit prop in the world, listed in `props.json` and in the
sidecar's `text_in_frame`. At most one title card and one credit card, 8 s together. Accessibility captions are a
separate `.srt` delivered beside the film, never burned into the frame.

## Inputs

- `brief.json`: `content_type`, runtime, fps, shot cap (from `render-studio-brief`).
- `premise.json`, `ending_image.md`, `beats.json` (seen / heard / withheld per beat), from `render-studio-premise`.
- Bible, at the world root, ids lowercase with dashes (`spare-key`): `characters/<id>.json` (with its voice block),
  `relations.json`, `timeline.json`, `world_rules.json`, `props.json` (from `render-studio-story-bible`).
- The rule file for the type: `content/<content_type>.md`. Read it first; its numbers go into the sidecar.

## Artefacts

| File | What it is |
| --- | --- |
| `script/script.fountain` (story types) or `script/script.av.md` (documentary, explainer, ad, long-form) | The script. One template per type in `templates/`; all but the long-form excerpt pass the checker. |
| `script/script.json` | Sidecar `studio.script.v1`: thresholds, beats with times and carriers, every spoken line with its id. Shape: `templates/<type>.json` (every type but the long-form one, which has only a script template). |
| `script/drafts/r<n>.*` and `script/notes/r<n>.md` | Each draft kept; each round's notes as WHERE / PROBLEM / CHANGE / KEEP. |
| `script/table_read/<line id>.wav` | One take per spoken line (`audio.speak` on the hosted Render Box, see step 7). |
| `out/report.json` | `script_check.py` output, in the kit's `studio.report.v1` envelope, `kind: "script"`. |
| `pipeline/stages/script.json`, `pipeline/gates/script.json` | Stage and signed gate records; the kit driver writes them, never you. |

## Loop

1. **Load the type.** Copy the numbers from `content/<type>.md` into the sidecar: `runtime_s`, `words_per_second`,
   `spoken_share_max`, `hook_deadline_s`, `max_line_words`, `turn_window`. Copy the template's layout, not its story.
2. **Beat sheet.** Expand `beats.json` into sidecar beats with `t0`/`t1` in seconds, contiguous from 0 to the runtime.
   Each beat states `seen`, `heard`, `carrier` (composition, performance, prop, light, sound or cut), `change`, and
   `value_before`/`value_after` on −1..1 differing by at least 0.3. Set `hook` (beat, question, answered_by) and
   `ending` (beat, image, sound). Write the ending beat first.
3. **Three drafts, apart.** Write 3 drafts from the same beat sheet without showing them to each other. Fountain: one
   `[[beat:<id> ...]]` note before each beat. A/V: one row per shot, audio entries labelled `NARR:`, `SOT (NAME):`,
   `VO (NAME):`, `DLG (NAME):`, `MUSIC:`, `SFX:`, `AMB:`, `SILENCE:`, joined by `<br>`.
4. **Role-play pass.** Per character, a separate model call gets only its bible file and what it knows at that beat,
   and rewrites its lines; keep a line only if the character would say it. This removes people explaining feelings.
5. **Cut pass.** Delete every spoken line the picture or the sound already shows; then check the word budget.
6. **Check.** Run the numbers (below). Fix every blocker before any vote.
7. **Table read.** One take per line in the voice stage's voice: `audio.speak` on the hosted Render Box (a free
   render); in the open image a service you choose, and a paid one needs the owner's approval. Put the WAVs in the spec as `table_read`; the checker reads each duration from its header. With
   no approved TTS, the check records `script.table_read` as `not_applicable: no_tts_approved` and timing rests on the
   word estimate. Optional round trip: `audio.transcribe` on a take; a missing word means the line is unclear.
8. **Revise from the top down,** at most 4 rounds: story notes first (does each beat cause the next), then scene, then
   line. Each round is a pairwise vote of r(n) against r(n−1). Keep r(n) only on a win; stop when a round has no
   substantive note or after 2 rounds with no win.
9. **Lock vote** on the surviving draft (gate below).

Write `script_check.py` from this folder into the world as `pipeline/checks/script_check.py` (the path the stage's
`code` lists) and the spec as `script_spec.json` at the world's top, whose folder its paths are read from
(`world_change {world_id, write: [{path, content}, ...]}`: text goes in as it is). Then run from the world:

```
call_start {op: "sandbox.run", world: {id: "<world id>"},
            params: {runtime: "python", entry: "pipeline/checks/script_check.py", argv: ["script_spec.json"]}}
script_spec.json: {"script": "script/script.fountain", "sidecar": "script/script.json",
            "characters": ["characters/mara.json"], "props": "props.json",
            "table_read": {"l01": "script/table_read/l01.wav"}}
```

`call_wait`, then read `out/report.json`: `verdict`, `blockers_failed`, each check's `value` and `where` (times, beat
id). Standard-library Python 3.11; it parses this A/V layout and this Fountain subset only (no full parser installed). Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what is audio.speak good for and not for"}`; `docs_list {q: "limits of audio.speak"}`.

## Checks (`script_check.py`)

| Id | Kind | Pass rule |
| --- | --- | --- |
| `script.parse` | blocker | Script parses; its spoken blocks equal the sidecar's `lines` in order; a missing field is named |
| `script.cast` | blocker | Every speaker cue is a bible character (`cue`, else `name`, upper-cased), or `NARRATOR` |
| `script.props` | blocker | Every `props_used` and `text_in_frame` prop is in `props.json` |
| `script.runtime` | blocker | Beats contiguous from 0; last `t1` within ±2% of `runtime_s` |
| `script.timing` | blocker | Each beat's speech (words ÷ wps + pauses) fits inside it; table read within ±10% of estimate |
| `script.spoken_share` | blocker | Spoken seconds ÷ runtime ≤ `spoken_share_max` (30% story films, 70% hard ceiling) |
| `script.hook` | blocker | Hook beat starts at 0, ends by `hook_deadline_s`, has seen and heard, is answered by a later beat |
| `script.beat_change` | blocker | Every beat has a `change` and a value shift of at least 0.3 |
| `script.turn` | blocker | With `turn_window` set (story types): exactly one `"turn": true` beat, `t0` inside it, value sign flips |
| `script.carriers` | blocker | Every story beat has `seen`, `heard` and a carrier from the six; never text, caption, card or UI |
| `script.no_text` | blocker | No text-carrier phrase (caption, super:, lower third, on-screen text, title card, bullet points ...) and no quoted string in action unless declared in `text_in_frame`; ≤1 title, ≤1 credit, ≤8 s |
| `script.ending` | blocker | Ending beat is the last story beat and reaches the final 10% |
| `script.loops`, `script.rehook` | blocker | youtube-long: each loop opens before it closes, before the CTA, one in the middle third; re-hooks ≤ 90 s apart |
| `script.parts`, `script.sot_source` | blocker | Explainer: beats' `part` in the six-part order. Documentary: each SOT line has `source {take, in, out}` |
| `script.line_length`, `script.table_read` | warning | Lines over `max_line_words`; no table read. Justify in the gate |

## Gate

- **Numbers first.** Any failed blocker is a fail; no vote is read (the kit's `votes.reduce` returns `fail` before it
  looks at answers).
- **Voters are shown** the script, the sidecar's beat table, `content/<type>.md`, the brief, the bible files, the
  cliché list `cliches.md` and the check report. Not your notes or drafts.
- **Ballot.** `votes.plan_ballots` with `mode: "rubric"`, `lock: true` (3 orders), the 7 criteria in `criteria.json`,
  3 voters from 3 model families, none the writer's family. For each revision round, `mode: "pairwise"` r(n) against
  r(n−1), both orders. Voters must cite a beat id or line id for every score; an uncited score abstains.
- **Pass rule.** All blockers pass, and 3 of 3 voters score every criterion at 4 or more. A `continuity` finding is
  binding only when quoted against a bible file.
- **On fail.** The driver retries this stage twice with the fix note. Then it bounces to `fix.earliest_stage`:
  `premise` when the hook, turn or ending fails, `bible` for a continuity or character fault. After 2 bounces,
  or 2 `no_majority` votes in a row, it escalates to the owner with the vote table.
- **Calibration.** Voters are admitted on `calibration/script.json`: 3 good scripts, 3 bad, 1 planted flaw (a
  character naming her own feeling), plus the beats shuffled and reversed for the temporal `causality` criterion.

## Rules

- **Write the ending image first.** Every earlier beat must lead to it; a script written forwards drifts.
- **Time every word.** 2.5 words a second unless the content file says otherwise; reading speed is fixed by people,
  not by the model, so an over-long script is cut, not sped up. Spell numbers as spoken ("seventeen ninety-four"),
  or the word count under-times them.
- **One action and one change per beat.** A beat with no change is a cut candidate; generators make one action per shot.
- **Dialogue only where the image cannot carry it.** Spoken share is a blocker because the owner rule says picture
  and sound carry the story; a line the picture already shows is noise on two tracks.
- **Name every sound.** Each beat's `heard` becomes a cue in `sound/cues.json`; agents cannot hear, so an unnamed sound is
  never made or checked.
- **One clear version.** Lines carry stable ids (`l01`...). A later stage that changes a line changes the sidecar too,
  so the driver reruns only the stages downstream of it.

## Worked example: *Out of Tune* (75 s, short-drama rules)

Locked beats: b1 0–12 s the sour key (hook), b2 12–30 days passing, b3 30–45 she tunes it, b4 45–55 the power cut
(the turn, inside 41–56 s), b5 55–75 the lullaby; the premise plans 1 line of 3 words. The sidecar splits b1 at 7 s
(`b1` 0–7 the key and the lid, `b1b` 7–12) so the hook lands by the 8 s deadline. Draft r1: 6 lines, 31 words,
12.4 s, share 16.5%. Two blockers: `script.no_text` hit `Her phone lights up: "Practice?"`, an undeclared quoted
string, and `script.turn` failed because b4 ran −0.2 to −0.6 (the dark room as one more loss, no sign flip). r2
replaced the phone with the humidifier's click, wrote b4 as the note coming back true (−0.4 to 0.5), and cut lines
the picture shows ("It's out of tune again" over the sour key). r2: 2 lines, 12 words; it beat r1 3/3 in both
orders. Lock vote: one voter scored `originality` 3, citing l01 ("I wish I could hear it the way you do"), the
AI-wants-to-feel cliché. r3 cut l01, leaving l02 "Same time tomorrow?": 1 line, 3 words, 1.2 s, 1.6%, as the premise
planned; lock passed 3/3. Had the script needed more words, the fix note would go to `premise` to raise
`spoken_words_planned`, never past it. (A paper run of the checker rules, not a rendered film.)

## Do not
- Do not write `SUPER:`, `CAPTION:`, `TITLE:`, lower thirds or "text appears" anywhere; put the fact in an object,
  a performance or a sound.
- Do not let a character say what she feels, or the narrator say what the picture shows.
- Do not open a debate between drafts: independent drafts, independent revision, then a vote.
- Do not hand-edit `pipeline/` records or score your own draft.
- Do not copy a template's story; templates show layout and budget only. Read `lessons.md` before a retry.
