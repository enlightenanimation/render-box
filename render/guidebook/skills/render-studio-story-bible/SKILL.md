---
name: render-studio-story-bible
description: Build the story bible of a studio film as typed files (characters with persistent identity and per-scene states, relations, timeline, world rules, locations, props) and check them by code and by three model families before the script. Load it after the premise locks, or when a later gate finds a continuity error.
---

# Stage 2: story bible

**Stage 2, id `bible`.** From `render-studio-premise` (locked premise); hands to `render-studio-script`.

The bible holds every fact later stages must agree on: who is where, wearing what, holding what, when, and what the
world allows. Models keep facts badly over long context and well in explicit tables, so the facts live in small typed
files, and boards, prompts and shot cards are compiled from them, never retyped. Read `render-studio` first.

**Owner rule: frames are film, not slides.** No cards, panels, bullet lists, captions-as-content or web-page chrome on
a frame; picture and sound carry the story. In the bible this means: any text that may appear in a frame is a prop
with its words in `text`, lit and in perspective. Nothing else in the world shows legible text.

## Inputs

- The locked `premise.json`, `ending_image.md` and `beats.json` (gate `premise` passed and signed).
- `brief.json` for `runtime_s`. The premise's `slots.element_kind` becomes the central character's `kind`.

## Writes (one file each, so one change reruns only what reads it)

- `characters/<id>.json` (`studio.character.v1`): `want`, `need`, `flaw`, `lie`; a `persistent` block (silhouette,
  palette hex, costume, reference image paths, voice: diction, words per sentence, tics, 3 sample lines) kept apart
  from `states[]`, one per scene the character is in (outfit, emotion, hands, injuries). A non-human character with no
  face gets a `behaviour` sheet instead of expressions: each emotion as a measurable light or motion state.
- `relations.json`: dated edges `{source, target, type, power 0..1, trust −1..1, since_beat}`.
- `timeline.json`: per scene, story time (`story_start` as `day<N>T<HH:MM>`, day 1 first; `story_elapsed_h`) and
  screen time (`screen_s`), the characters present, and `polarity_in`, `polarity_out` (−1 to 1); `ending_sign` (1 or
  −1) for the last scene. Flashbacks are scene ids listed in `flashbacks`, never implied. `polarity_in` and
  `polarity_out` are the only source of the script sidecar's `value_before` and `value_after`: copy them, never retype.
- `world_rules.json`: numbered rules a checker can test ("R2: the AI speaks exactly once, in b5").
- `locations.json`: id, description, lighting motif, scenes.
- `props.json` (`studio.props.v1`): id, description, `text` (the exact words it shows, `""` for none) and `words`
  (the same split), `lit` and `in_perspective` for a prop with text, and `where` per scene: a character id, or
  `<location id>:<spot>` (`living-room:drawer`).

`bible.template.json` in this folder holds a complete example of every file. Scene ids equal beat ids from `beats.json`.

## Loop

1. **Extract.** One call reads the premise files and writes every bible file from the template shapes. Facts only
   from the premise; anything new (a name, a costume) is a decision, listed in `decisions.md` with one line of reason.
2. **Measure.** Write `check_bible.py` from this folder into the world as `pipeline/checks/check_bible.py` and run
   it on the world, where the bible, `beats.json` and `brief.json` sit at the root: `call_start {op: "sandbox.run",
   world: {id}, params: {runtime: "python", entry: "pipeline/checks/check_bible.py", argv: ["."]}}`, or locally
   `python3 check_bible.py .`. It writes `out/report.json` (`studio.report.v1`, kind `bible`); each failing check's
   `value` names the file, scene and field. Standard library only: networkx and jsonschema are not installed.
3. **Fix.** Change the smallest fact that removes each failure, never the check. Rerun step 2 until it is clean.
4. **Judge.** Run the gate below. For every cited contradiction, open the quoted text yourself: a real one is fixed in
   step 3 however the vote went.
5. **Hand off.** Later stages compile from the bible: a board prompt is the character's `persistent` block plus its
   `states[]` entry for that scene plus the location's lighting motif. Never paraphrase it by hand.

## Checks

- `bible.schema`: every file parses and has its fields; ids are lowercase with dashes.
- `bible.refs`: every character, prop, location and scene id referenced anywhere exists.
- `bible.orphans`: every character and prop appears in at least one scene; a character with a `want` appears in at
  least 2.
- `bible.states`: each character has exactly one `states[]` entry per scene it is present in, and none for others.
- `bible.time`: every `story_start` reads as `day<N>T<HH:MM>`; outside a listed flashback, a scene does not start
  before the previous one ends (`story_start + story_elapsed_h`).
- `bible.prop_place`: each prop has exactly one `where` per scene (a repeated scene key fails); a prop held by a
  character is held by one present in that scene. `bible.refs` checks the location id before the colon.
- `bible.relations`: a pair's edge changes only at a `since_beat` that exists and where both are present.
- `bible.screen_time`: the `screen_s` values sum to `runtime_s` within ±5%, and match each beat's `end_s − at_s`.
- `bible.value_change`: every scene's `|polarity_out − polarity_in|` is at least 0.3; the scene of the beat with
  `turn: true` flips sign (`script.turn` needs the same flip); the last `polarity_out` has the sign `ending_sign`.
- `bible.consistency`: the judged check in the gate.

## Gate

- **Numbers first:** all nine code checks pass, or no voter sees the bible.
- **Shown:** every bible file and the premise files as text, plus a one-page table per scene (who, where, holding
  what, wearing what, story time) generated from the files.
- **Voters:** 3, from 3 model families, none the family that extracted the bible. Each scores `timeline`,
  `world_rules`, `appearance` and `plot_logic` from 1 to 5 (5: nothing found; 3: one minor slip; 1: a contradiction)
  and must quote the two passages that contradict each other. For every causal link between beats it also states why
  the link holds; a link nobody can justify is a plot hole.
- **Pass:** 2 of 3 voters score every criterion 4 or more, and no contradiction is confirmed. A finding raised by only
  one family is "review": you check its quotes; if real, fix and rerun; if not, record it in the gate's warnings with
  your justification.
- **On fail:** the fix note names the file, scene and field. Retry up to 2 times; a fact that only the premise can fix
  bounces to `premise`, which reopens its lock.

## Rules

- Identity (persistent) and condition (state) stay apart. A costume change is a new `states[]` entry, never an edit to
  `persistent`, so boards for other scenes do not rerun.
- One fact lives in one file. A prop's place is in `props.json` only; the script and cards point to it.
- Every voice sample is a line the character could say on screen in under 3 s.
- A name-blind voice test needs at least 20 lines; below that, the voice gate compares each take to the voice spec.

## Worked example: *Out of Tune*

Two characters (`mara`, `ai`), one location, four props, five scenes from the beats. Screen time 12 + 18 + 15 + 10 +
20 = 75 s, exactly the runtime. The first check run failed twice. `bible.prop_place`: the tuning wrench was `mara` in
b3 and also `living-room:drawer` in b3 from a second sentence in the extraction; the fix kept `mara`.
`bible.value_change`: b4, the turn, went from −0.3 to −0.1: a change of 0.2 and no sign flip. The beat as locked
reveals the cause, so the number was wrong, not the story: −0.3 to 0.5, which the script sidecar then copies. (Had the
beat itself lacked a change, the fix would bounce to `premise` and reopen its lock.) In the vote, one family cited
"the AI speaks in b5" against R2; R2 says it speaks once, in b5, so that finding went to review and was recorded as a
false positive. The other two scored 5, 5, 4, 5: pass. The AI's `behaviour` sheet (hue 35° waiting, 32° attentive,
pitch-following when answering) replaces an expression sheet; look development measures it.

## Do not

- Do not store the bible as one long prose document; checks cannot read prose.
- Do not let the script or a prompt introduce a fact the bible lacks; add it to the bible first.
- Do not use real people as references for faces or voices.
- Do not install a graph database or a schema library for this; a few hundred lines of facts need neither.
