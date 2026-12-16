---
name: render-studio-brief
description: Write and check brief.json, the first stage of a studio film: runtime, frame rate, shot cap, routes, loudness targets, money cap with priced lines, voter families, owner gates and the licence ledger. Load it before any premise, whenever a film's scope or budget changes, or when a later gate fails on a number the brief sets.
---

# Stage 0: the brief

**Stage 0, id `brief`.** From `render-studio` (the owner's request); hands to `render-studio-premise`.

The brief is the contract every later gate measures against. Write numbers, not adjectives: a gate can check
`runtime_s: 75`, it cannot check "short". Read `render-studio` first for the stage order.

**Owner rule: frames are film, not slides.** No cards, panels, bullet lists, captions-as-content or web-page chrome on
a frame; picture and sound carry the story. The brief records the only text cards allowed: at most one title and one
credit card, under 8 s together (`frames_are_film`).

## Inputs

- The request, in the requester's own words. Keep it as `request.md` beside the brief and never rewrite it.
- `ops_list {}` output from the engine: which ops this host runs (Blender, `web.capture`, `sandbox.run`) decides
  `routes_allowed`. Generators for routes B and C are outside the image.
- Current prices from each provider's own page, read today. No price may come from memory.

## Writes

- `brief.json` (`studio.brief.v1`). Start from `brief.template.json` in this folder; every field in it is required.
- `request.md`, unchanged.

## Fields that matter

| Field | Rule | Why |
|---|---|---|
| `runtime_s`, `fps`, `frames` | `frames = runtime_s × fps` exactly; 24 fps unless asked | every later duration check counts frames |
| `card_s`, `shot_cap` | `(runtime_s − card_s) / 5 ≤ shot_cap ≤ (runtime_s − card_s) / 3` | a story short cuts at a 3 to 5 s average shot |
| `spoken_share_max` | 0.30 for story films, never over 0.70 | picture and sound carry the story, not talk |
| `audio` | −16 LUFS ±1 LU integrated, true peak ≤ −1 dBTP, LRA 4 to 12 LU, 48 kHz stems | the mix gate's B02, B03, B14, B23 read these |
| `routes_allowed` | only routes this host and this budget can run | a route with no budget line fails `budget.sum` |
| `content_type` | one of `short-vertical`, `youtube-long`, `short-drama`, `documentary`, `science-explainer`, `advertisement` | the script loads `content/<content_type>.md`; a narrative short is `short-drama` |
| `delivery` | on the open image: VP9 with Opus in WebM by default, AV1 when the call asks for an MP4 container, H.264 only if the operator enabled it, no HEVC; on the hosted Render Box: H.264 (x264) with AAC in MP4 by default, HEVC and ProRes from `media.transcode` | the host's encoders (`ops_list`) |
| `voters` | 3 families, none the family that generates the pictures; `paid_approved` false until the owner says yes | gates refuse a paid voter without that yes |
| `human_gates` | `animatic`, `mix`, `grade-deliver` | taste and sound need the owner |
| `licence_ledger` | one row per outside asset, font, sound or model output, with licence and credit | a delivery with an unlisted asset fails |

`allowed_licences` defaults to own, CC0, CC BY 4.0 (credited), MIT, Apache-2.0 and BSD. Non-commercial, no-derivatives
and share-alike assets are refused; a GPL program may run only as a separate program, with `flag: "separate program"`
on its ledger row (the template's FluidSynth row: LGPL, with GPL-3.0 readline).

## Loop

1. **Make.** Copy `brief.template.json`, fill every field from the request, and write `request.md`. Where the request
   is silent, use the defaults above and list each default you chose under `assumptions` in `brief.json`.
2. **Price.** One budget line per paid stage: `unit_cost`, `count`, `total`, `paid`, `approved`, `spent`, and `route`
   on a line for route B or C. The script's TTS table read is a line too (stage `script`). Count retries in `count`.
   Include the voter calls: a lock gate with 3 voters, 3 orders and 5 criteria in separate calls is 45 calls
   (the kit's `votes.plan_ballots` reports it as `estimate.calls`). Put the date the prices were read in
   `prices_checked_on`.
3. **Measure.** Write `check_brief.py` from this folder into the world as `pipeline/checks/check_brief.py` (it is the
   stage's `code`), then run it on the world: `call_start {op: "sandbox.run", world: {id}, params: {runtime: "python",
   entry: "pipeline/checks/check_brief.py", argv: ["brief.json"]}}`, or `python3 check_brief.py brief.json` locally.
   It writes `out/report.json`, the full `studio.report.v1` envelope (`schema`, `kind`, `inputs`, `code_digest`,
   `thresholds`, `thresholds_sha256`, `checks[{id, kind, status, value, limit, where, tool}]`, `blockers_failed`,
   `warnings_raised`, `verdict`); each failing check's `value` lists the fields at fault.
4. **Adjust.** Fix every failing field and run step 3 again. Do not loosen a limit to make it pass: change the
   scope (fewer shots, a cheaper route, a shorter film) or ask the owner for a bigger cap.
5. **Ask.** Send the owner one message with the cap, the subtotal plus reserve, and the list of paid lines. Set
   `approved` and `voters.paid_approved` only after their yes, and record who approved and when. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what is interactive.play good for and not for"}`; `docs_list {q: "limits of interactive.play"}`.

## Checks and gate

- `schema.brief`: every template field present with the right type; `content_type` one of the six;
  `prices_checked_on` an ISO date no more than 14 days old (the template's `YYYY-MM-DD` fails on purpose);
  `frames = runtime_s × fps`; the shot-cap rule;
  `spoken_share_max ≤ 0.70`; `audio.target_lufs` within −24 to −14; `true_peak_dbtp ≤ −1`; `lra[0] < lra[1]`;
  every route in `routes_allowed` is A, B, C, E or 2D; `voters.families` holds 3 distinct names;
  `frames_are_film.cards_total_s_max ≤ 8`; every ledger licence is in `allowed_licences`, or is GPL and flagged.
- `budget.sum`: each line's `total` equals `unit_cost × count` within 0.01; subtotal plus `reserve_share × subtotal`
  is at most `cap`, with `reserve_share` at least 0.4; route B and C each have a line when allowed; no line has
  `spent` above 0 while `approved` is false.

The gate is checks only, no vote. Pass when both checks pass. On fail, the report names the field; fix it and rerun.
A brief change later changes its key, and every stage reruns: after the premise lock, change the brief only for a
real scope change, and say which stages it will rerun.

## Rules

- Every number has a unit in its name (`_s`, `_lufs`, `_dbtp`). Units in names stop silent 1000× errors.
- A price is a fact with a date or it is not in the brief. Provider prices change; the date says when to re-read.
- The reserve is at least 40% of the subtotal. Research reports about 3 generations per kept shot.
- The brief never names a person, brand or franchise as a look or voice to imitate. Describe the look in words.

## Worked example: *Out of Tune*

75 s at 24 fps is 1,800 frames. With 5 s of cards, the shot cap must sit between 70 / 5 = 14 and 70 / 3 = 23.3; 22
passes. `content_type` is `short-drama`. Spoken share max 0.30. Eight paid lines total 38.28 USD: look development
5.00, boards and anchors 5.98, table read 0.30, route C drafts 3.00 and finals 12.00, route B 2.00, voice 1.00, voter
calls 9.00 (450 calls). Reserve 0.4 × 38.28 = 15.31; 38.28 + 15.31 = 53.59, under the 120 cap: `budget.sum` passes. A
first draft priced route C finals at 0.75 × 16 but wrote 10.00: `budget.sum` failed on that line, and the fix was the
total, not the cap. Cycles time for route A is `not measured` until a benchmark runs, so it is recorded, not guessed.

## Do not

- Do not start the premise before both checks pass.
- Do not set `approved` or `paid_approved` yourself, and do not spend on a line before it is approved.
- Do not leave a field blank to fill later: a missing field fails `schema.brief`.
- Do not copy wording from a brief template you found online; write the brief from the request.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Create the film world** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `request.md`, `brief.json` copied from the template and `pipeline/checks/check_brief.py` · check: every field of the template is present, none left at its placeholder · search: "film brief", "brief template"
2. **Price the paid lines** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: one budget line per paid stage with unit cost, count, total and route; subtotal plus reserve under the cap · search: "budget line", "paid stage cost"
3. **Measure** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the brief check reports no failing field; a failing field is fixed, never the limit · search: "check brief", "runtime cap"
4. **Gate and tag** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` writes `pipeline/stages/<id>.json` and `pipeline/gates/<id>.json`, then `world_tag {world_id, version, name, checks}` names the gated version · check: the owner's answer is recorded in the gate record before `premise` starts · search: "brief gate", "owner approval"
### Assemble by merge
Nothing to assemble: the brief is one author's file on trunk. Later stages branch from this stage's tag; if the owner changes a field, the brief is changed on trunk and every open stage branch merges trunk in (`world_merge`, the stage branch being the world merged into) before its next gate.
