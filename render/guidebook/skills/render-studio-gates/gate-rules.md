# Gate rules: what the kit enforces, and where

The detail behind `SKILL.md`'s loop for the five gates of the 8 Dec 2026 expansion map. Each rule is code, and each
has a contract test in `execution/tests/runtime_contracts/test_render_studio_gates.py` that fails if it is removed.

## The answer a voter returns (`gate.cited_ballots`, `votes.py`)

```json
{"scores": {"identity": 3, "staging": 5},
 "cites": [{"criterion": "identity", "evidence": "evidence/boards-s07/c2_sheet.png", "frame": 31},
           {"criterion": "staging", "evidence": "evidence/boards-s07/c2_sheet.png", "frame": 12}],
 "must_fix": [{"criterion": "identity", "issue": "cardigan from b5", "evidence": "evidence/boards-s07/c2_sheet.png",
               "frame": 31}]}
```

- A cite counts only inside the ballot's pack: `evidence` is the path of a file the ballot showed and, when the
  subject lists its tile `frames`, `frame` is one of them (`votes.cite_ok`). Anything else abstains.
- Every rubric answer carries cited `must_fix` items for the criteria it fails, or, when it fails none, a cited
  `none_because: {reason, evidence, frame | timecode | crop}` (`votes.must_fix`).
- An answer contradicting itself abstains whole: a must-fix on a criterion it did not fail, or nothing to fix while it
  fails one (`votes.ballot_scores`).
- A must-fix item (same subject, criterion, file and frame or timecode) named by a majority of the voters whose own
  median fails that criterion fails its candidate whatever the tally says. `reduced.must_fix` lists the items and
  `reduced.fix_draft` holds the fix note's WHERE and PROBLEM lines.

## Controls and calibration (`gate.calibration`, `votes.py`)

- A live rubric vote carries at least one planted control (`VOTE_RULES['min_controls']`): a subject from this film
  with one flaw, `flaw: {criterion, frames: [first, last]}`, on one of the vote's criteria. Calibration and pairwise
  plans carry none. A voter catches a control when it fails it and names a must-fix on the flaw's criterion at a frame
  inside the flaw; one that misses any control abstains on every candidate (`reduced.controls_caught`).
- Each ballot carries the voter's `temperature` (0 to 2, default 0) and a `sampling_seed`.
- A pack needs a `shifted` copy and a `blind` probe (`VOTE_RULES['pack_minimum']`), each naming with `of` a judged
  item; a shifted copy expects what its original expects, a blind probe expects `fail`. Probes never count toward
  accuracy.
- A planted flaw is caught only with a cite hit, as for a control (`cite_hit_rate`); a miss bars admission.
- `barred`: the criteria a voter judged differently on the shifted copy (an abstain on either counts as a flip) or
  passed with no picture. A voter's `barred` list in the ballot spec removes those criteria from its ballots.
- Per criterion: `splits` (some voter passed it on one judged item and failed it on another), `retire` (it never
  split), `passed_blind_by` and `reword` (someone passed it blind: reword it or make it numeric).
- Not built yet: owner-versus-vote rank correlation at locks, planted packs for physics and audio, and shadow ballots
  for new voters.

## No repeat (`gate.no_repeat`, `driver.py`)

Each gate round's history row keeps `change_sha256` (the digest of its fix's CHANGE line, case and spacing ignored;
the whole note when it has none), `cause`, `criterion` and `score` (the median of the reduced vote's per-criterion
scores). After a failed round, `driver.stalled` compares it with the earlier rows that are not crash repairs:

| Finding | What the driver does |
|---|---|
| `repeated_change`: the CHANGE was already tried | escalates at once |
| `same_criterion`: the fix's criterion failed before | bounces at once to `fix.earliest_stage` |
| `no_gain`: the score gained less than `LOOP_RULES['min_gain']` (0.5) on the last scored round | bounces at once |

All three write `pipeline/diagnosis/<stage>.md` with the history table. A fix with `cause: crash` neither counts nor
is counted. The 0.5 limit comes from one source and is unmeasured here; tune it on the first films.

## Stage verdicts and coverage (`gate.verdicts`, `records.py`, `driver.py`)

- `run_stage` returns `verdict`: `done`, `partial`, `needs_input`, `refused` or `failed`, and `remaining_defects`
  (empty only for `done`). Any other value escalates the stage as an error.
- `needs_input`, `refused` and `failed` store the stage record and escalate with the defects; no gate runs.
- A `partial` stage goes through its gate, and a pass then needs a person's `human.approved_by`.
- A report check may state `coverage` (0 to 1). A passing check under `GATE_RULES['min_coverage']` (0.8) makes the
  gate escalate (`records.low_coverage`).
- Not built yet: the delivery list of unchecked items, who watched and listened, and warnings verbatim.

## Preregistered targets (`gate.preregistered`, `records.py`, `driver.py`)

- Every graph stage names `gate.targets`; `driver.validate_graph` refuses one without it. The file
  (`studio.targets.v1`, `targets.template.json`) holds `thresholds`, `metrics` and optional `expected`.
- The driver keys the targets file as the stage's last input, so it must exist before the first attempt
  (`input_missing` otherwise) and any edit reruns the stage. The record carries its `targets` reference.
- `records.report_problems` fails the gate when the report's `thresholds_sha256` is not the digest of the targets'
  thresholds (`targets_moved`), or when a declared metric has no pass or fail row (`metric_missing`).
- Not built yet: shot cards writing their own acceptance checks, and card QA questions scored by code.
