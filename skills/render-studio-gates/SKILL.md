---
name: render-studio-gates
description: Run the gate that ends every studio stage: build and hash the evidence pack, run the numeric checks, plan and send a batched vote of three model reviewers from different families, reduce it, sign the gate file and write a fix note on fail. Load it before the first gate of any film, when building a calibration pack, or when a vote splits.
---

# Gates

A gate decides whether a stage's outputs may feed the next stage. Numbers come first and cannot be outvoted; then three
model reviewers from different families vote on what numbers cannot see; the owner judges taste at three locks. A
failed gate reruns only its own stage. Read `render-studio` for where gates sit.

**Owner rule: frames are film, not slides.** No cards, panels, bullet lists, captions-as-content or web-page chrome on
a frame; picture and sound carry the story. Every picture gate carries the slide question in its ballot. In
the kit's `not-slide` report a `lint.*` failure fails before any vote; `pixel.*` hits combine with the slide votes.

## Records

- `pipeline/targets/<stage>.json` (`studio.targets.v1`, `targets.template.json`): thresholds, the metrics the
  report must measure and any expected facts, written **before any candidate exists**; the graph names it as
  `gate.targets` and it is keyed as an input, so moving a target reruns the stage.
- `pipeline/stages/<stage>.json` (`studio.stage.v1`): key, outputs, receipts, targets and the stage's own `verdict`
  (`done`, `partial`, `needs_input`, `refused`, `failed`) with `remaining_defects`.
- `pipeline/gates/<stage>.json` (`studio.gate.v1`): `approves` (the stage record's digest, outputs included),
  `evidence` and `evidence_digest`, `numbers` (`report`, `blockers_failed`, `warnings` with justifications), `votes`
  (`plan_sha256`, `answers`, `reduced`), `human`, `verdict` (`pass`, `fail`, `escalate`), `fix`, `history` (each
  round's change digest, cause, criterion and score), `voter_models`, then `kid`, `signed_at`, `signature`. The driver
  signs (HMAC-SHA256); you never write one by hand. `pipeline/diagnosis/<stage>.md` says why it stopped retrying.
- `calibration/<gate>.json` (`studio.calibration.v1`): see `calibration.template.json`.
- Every measuring command writes `out/report.json` (`studio.report.v1`): per check `id`, `kind` (blocker or warning),
  `status` (pass, fail, not_applicable with a reason), `value`, `limit`, `where`, `coverage` (0 to 1). A missing tool
  is `fail` with value `not_measured`, never a pass. Its `thresholds` are the stage's frozen targets exactly.

## The evidence pack (built by tools, never hoped for)

- **Text stages** (premise, bible, script): the files as text, and a diff against the last passing version.
- **Picture:** a contact sheet of 12 to 16 frames (uniform, every cut, every motion peak), 4 columns, tiles 384 px
  wide, timecode `HH:MM:SS:FF f<n>` small in the lower-left corner and repeated as text before each tile; a
  side-by-side with the previous version at the same timecodes; a cut strip (cut−2, cut−1, red divider, cut, cut+1);
  face and hand crops at 2×; per-frame metric plots as images. Kit: `sheets <kind> spec.json`, kinds `contact`,
  `side-by-side`, `cut-strip`, `onion-skin`, `crop`, `guides`, `metric-plot`, `shot-lengths`, `scopes`.
- **Sound (agents cannot hear):** the cue sheet, per-stem measurements (`per_second.json`), the audio sheet (one
  1,600 px PNG per 20 to 30 s window plus `audio_sheet.json`: cuts, words, beats, effects, short-term loudness and a
  spectrogram per stem) from `audio-sheet spec.json`, the `mix-gate` report, and 2 to 3 labelled reference strips.
  Voters judge alignment (does the swell land on the turn, does the word sit in a dialogue pocket), never what a sound
  is or whether it sounds good.
- Hash every file into `evidence_digest`. A gate without the hash does not start.

## Loop

1. **Measure.** Upload the kit once per kit version (on MCP, `fs_upload` from disk, never file contents in
   arguments; `POST /render/uploads` answers `present` for bytes already held), then run the stage's checks:
   `sandbox.run {runtime: "python", entry: "studio_main.py", argv: [<command>, "spec.json"]}` with the kit as inputs
   (`studio/<module>.py` plus `studio_main.py`), or the stage skill's own script (`check_brief.py` and the like).
   Read `out/report.json`. Any `blockers_failed` entry (a `not-slide` lint is a blocker) is a fail: skip to step 6.
2. **Plan the ballots.** Copy `ballot-spec.template.json`: gate, candidates (with each sheet's tile `frames`),
   criteria (4 to 7, anchors at 1, 3 and 5), voters (with the `barred` and `temperature` calibration gave) and at least
   one planted `control` from this film (a candidate copy with one flaw, `flaw: {criterion, frames}`).
   `votes.plan_ballots(spec, seed)` shuffles criteria and options per voter, stamps temperature and a sampling seed on
   each ballot, and refuses: fewer than 3 voters, two of one family, the generator's family, a voter not admitted by
   calibration, a paid voter before the owner's one approval, a live rubric vote with no control, more than
   `max_calls`. Read `estimate.calls` (controls are ballots too).
3. **Send, batched.** One call per voter per candidate holds the whole pack and all criteria, the slide question
   included; never say which subject is a control. At a lock (L) each criterion is its own call, in 3 shuffled orders.
   Pairwise ballots run both orders (A/B, then B/A) with labels from `KMPRTX`. Voters list each tile's objects, then
   answer with cited scores and `must_fix` items, or a cited `none_because` (shape in `gate-rules.md`).
4. **Reduce.** `votes.reduce(plan, answers, numbers)`. Rubric: the median over orders per criterion; a voter passes
   when every criterion is 4 or more; pass on 2 of 3 (3 of 3 at a lock), fail on 2 of 3, otherwise `no_majority`.
   Pairwise: a win counts only when both orders agree; a tie is no win. An answer abstains when a cite falls outside
   its pack, when it lacks must-fix or none-because, or when they contradict its scores; a voter that misses a control
   abstains on the whole vote. A must-fix item a majority names fails its candidate (`reduced.must_fix`,
   `reduced.fix_draft`).
5. **Owner.** At `animatic`, `mix` and `grade-deliver` the gate needs `human.approved_by`. Send the owner the pack and
   vote table; the orchestrator records the yes. Never fill it in yourself.
6. **Decide.** Pass: the driver signs and the next stage may start. Fail: write the fix note (below); retry the stage up
   to 2 times; then bounce to `fix.earliest_stage`. Escalate to the owner with the vote table after 2 bounces or 2
   `no_majority` in a row. A tie is never broken by one judge: at most, one call of the strongest admitted model may
   add a note to the escalation for the owner. A `partial` stage or a passing check with `coverage` under 0.8 escalates
   instead of passing; `needs_input`, `refused` and `failed` escalate without a gate.
7. **Pick among candidates** (best-of-n). Of the candidates that pass, keep the one with the highest median score
   across all criteria; break a tie with a pairwise ballot between the tied ones in both orders.

**Fix note** (`fix`): `earliest_stage`, `frames: [a, b]`, `criterion`, `cause` (`contradiction`, `backend_ignored`,
`stale_reference`, `missing_tool`, `crash`), and `note` in four lines: WHERE (file, shot, frame range), PROBLEM (what is
wrong, measured or cited), CHANGE (the one change to make), KEEP (what must not move). Start from `reduced.fix_draft`.
**No repeat:** a CHANGE already tried escalates; the same criterion failing twice, or a vote score gaining under 0.5,
bounces at once. Crash repairs count apart (`gate-rules.md`). Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what is sandbox.run good for and not for"}`; `docs_list {q: "limits of sandbox.run"}`.

## Calibration (before a voter may vote)

Build `calibration/<gate>.json` with at least 3 `good`, 3 `bad` and 1 `planted_flaw` item (`scene_good` and
`slide_positive` items are extras and do not count toward them), hard negatives from this film's own subject (macro
textures, dark frames; for the 2D variant, a flat-shaded 2D background), slide positives (HTML cards, title cards,
UI), a shuffled and a reversed sheet for temporal criteria, a `shifted` copy (1 to 2 px) and a `blind` probe (no
picture), each `of` a judged item. Each planted flaw names its `flaw: {criterion, frames}`. `votes.reliability(pack,
plans, answers)` admits a voter with accuracy at least 5/6, every planted flaw failed with a must-fix cite inside it,
and a first-position rate between 0.30 and 0.70. It bars a voter from each criterion it flips on the shifted copy or
passes blind (`barred`, copied onto the voter in every spec) and marks criteria to `retire` or `reword`
(`gate-rules.md`). One that misses shuffled or reversed items is barred from temporal criteria only. Rerun it when a
model or a rubric changes. Never ask a voter whether frames are in order: check order by code.

## Checks this skill owns

- `gate.vote`: the reduction above, with blockers read first.
- `gate.calibration`: every voter on a ballot was admitted on this gate's current pack and caught its controls.
- `gate.cited_ballots`: cites inside the pack, must-fix or none-because, contradictions abstain, majority item fails.
- `gate.no_repeat`: a repeated change escalates; a stalled criterion or score bounces at once, with a diagnosis.
- `gate.verdicts`: typed stage verdicts with remaining defects; a pass on low check coverage escalates.
- `gate.preregistered`: targets frozen and keyed before candidates; other thresholds or a missing metric fail.
- `not-slide` (kit): lints `lint.card`, `lint.budget`, `lint.prompt`, `lint.dom`, `lint.ffmpeg` (any problem
  fails), then pixel checks `pixel.ocr`, `pixel.rectangle` (flat rectangles over 10% of the frame), `pixel.depth`
  (fewer than 3 depth bands), `pixel.static` (a still run of 24 frames outside a hold) and the slide votes, joined by
  `not_slide.decide`. Fail on 2 slide votes, or 1 vote with 2 pixel checks hit; escalate on 1 vote with 1 check, on
  OCR not measured, or on 0 votes with 2 or more; else pass. Exemptions are declared on the shot card as
  `exempt: [{check, reason, region?}]`, where `check` is the bare pixel check name (`ocr`, `rectangle`, `depth` or
  `static`); any other value fails `lint.card`.
- Mix blockers `B01` to `B24` and warnings `W01` to `W08` come from `mix-gate`; `render-studio-mix` owns them.

## Rules

- Numbers overrule votes. A failed blocker is a fail even if all three voters love it.
- One decision per call. Batch the criteria of one candidate, never many candidates in one call: batching items
  changes 6 to 22% of verdicts.
- Put no captions, scores or arrows on a picture you ask about: overlays sway vision judges.
- Ask narrow, factual questions with anchors; describe first, judge second.
- The generator's family never decides on its own work.

## Worked example: `boards-s07` (piano key macro, best-of-3)

`not-slide` on candidate c2: OCR 0 words at confidence 80, length 3 or more. One flat rectangle of 14% (the key bed),
exempted on `shots/S07.json` as `{check: "rectangle", reason: "key bed, the keys are the subject"}`: `checks_hit`
0. The ballot: 3 voters × (3 candidates + control c4) × 1 order = 12 calls, at `max_calls` 12. All three voters
fail c4 with an `identity` must-fix at f24 or f31, inside its planted flaw: everyone's votes count. c2 scores
(carries_beat, matches_card, identity, not_slide): v1 5, 4, 4, 5; v2 4, 4, 3, 5 (must-fix: tile f31, cardigan from
b5); v3 5, 5, 4, 5. Two of three pass, no slide votes, and v2's must-fix is named by one voter only: c2 passes. c1
failed: v1 and v3 both named `identity` at `c1_sheet.png#frame=12`, so `reduced.must_fix` lists it and
`fix_draft` starts the note. c3 passed too, but with a median of 4 across all criteria against c2's 4.5, so c2 is
kept. v2's cite goes into the next board's KEEP line. Calibration had barred an earlier v2: a first-position rate of
0.74 on the pairwise pack.

## Do not

- Do not rerun a vote until it passes; fix the stage, or escalate.
- Do not judge sound by asking a model what it hears; it hears nothing.

**Kit:** `votes`, `records` and `driver` run in the orchestrator; `sheets`, `audio-sheet`, `mix-gate`, `not-slide`,
`picture` and `lipsync` run in `sandbox.run` (`docs/agents.md#the-studio-kit`). A gate the driver did not sign is not a pass, so
never start a paid stage on one.

Procedure in the world tree: `procedure.md` beside this page.
