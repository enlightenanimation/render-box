---
name: render-studio-shot-cards
description: Write and lint the studio film's shot cards (shots/<id>.json with size, lens, mount, move and its reason, axis side, timed beats, one motivated key light, palette token, carrier, sound split by stem, prohibited list, route, duration), then translate each card into a Cycles, H3 or Omni prompt. Load it after the script locks and before look development, boards or any shot prompt.
---

# Shot cards

**Stage 5, id `shot-cards`.** From `render-studio-score-sound` (stage 4, the tempo map); hands to
`render-studio-look-dev`.

A shot card is the contract for one shot: every later stage (boards, previs, anchors, shots, edit, sound) reads it,
and every gate checks the picture against it. Read `render-studio-frames-are-film` first: a card's `carrier` is how
its beat reaches the audience, and it is never a caption, overlay, card or UI.

## Inputs

- The locked script and its JSON sidecar (scenes, lines, timed table read), `beats.json` (seen, heard, withheld per
  beat), `brief.json` (fps, runtime, shot cap, cost cap), `props.json` and the bible's character states.
- `music/tempo_map.mid` from stage 4. Palette tokens name scenes of `look/colour_script.json`, which look-dev
  writes next from these cards.

## What it writes

- `shots/<id>.json` (`studio.shot.v1`), one per shot, titles and credits included. Start from
  `shot_card.template.json`; a full three-shot scene is in `example/shots/`.
- `targets.json`, beside `shots/` and never inside it (the lint reads every JSON in `shots/` as a card): what
  `card_lint.py` checks against (template: `example/targets.json`).
- `checks/shot_cards/report.json`: the lint report (`studio.report.v1`, `kind: "shot_cards"`).

## The fields that matter

These forms are canonical: previs, lighting, anchors and every later stage copy them from the card unchanged.

- `id`: `S<nn>` (`S08`), upper-case S, in film order; never `s08`. `size`: `EWS`, `WS`, `MS`, `MCU`, `CU`, `ECU`.
  `angle` in words; `lens`: a number, focal length in mm on a 36 mm sensor; `mount` with lens height.
- `move`: one of `static`, `pan`, `tilt`, `push_in`, `pull_out`, `truck`, `crane`, `handheld`; `move_detail` the
  distance or angle and time (`"0.4 m over 4 s"`, `"none"` when static); `move_reason`, the story reason.
- `axis_side`: `A` or `B` of the scene's line of action, or `on` for a shot on the line; `axis_cross` holds the
  reason when a shot crosses on purpose. `screen_direction` and `eyeline` in words.
- `action`: one clause, at most 14 words, no "then". `beats`: `{t: [s0, s1], seen, heard}` covering the whole shot.
- `duration_frames` (the cut length) and `handles_frames`, per side: 24 at 24 fps for routes B, C and E, 0 for A
  and 2D. Previs, lighting and anchors build frames *in − handles … out + handles*, with in and out from
  `animatic/cuts.json`, so a route B or C clip's first and last frames are the anchors and the edit trims to the cut.
- `light_kit`: `kit` (a kit name in the lighting stage's `light_kits.json`, such as `night_practical`), `key` with
  `source`, `motivated_by` (a thing in the world), `kelvin`, `side`; `fill` with `source` and `kelvin`;
  `key_to_fill` as a number (`6` means 6:1, as in `colour_script.light.key_to_fill`); `practicals`. One motivated
  key per shot. `light_change`: `false`, or the reason the light changes during the shot (anchors reads it).
- `wardrobe`: `{<char>: "<locked phrase>"}`, the costume phrase from the bible state, repeated word for word in
  every prompt and read by boards and anchors; `{}` when no character is in frame.
- `palette_token`: a scene id in `look/colour_script.json` (`"SC2"`), whose tokens the prompt's palette words use.
  `colour_target`: the shot id when `colour_script.shots` has an override for it (`"S08"`), else the scene id.
- `depth_layers`: foreground, middle, background, each something the camera can see.
- `sound_line` (one sentence) and `sound`: `ambience`, `music`, `effects` (with times), `silences`
  (`[{t: [s0, s1], floor_dbfs: [-70, -55]}]`, a planned drop-out; `[]` when none), `hierarchy` (loudest first).
  Silence is a cue: whenever a beat's `heard` says something drops out or goes quiet, a silence must cover it.
- `carrier`; `diegetic_text`: the lines allowed on screen, each the exact `text` of one of `prop_ids` (prop ids in
  `props.json`, lit and in perspective), so its words are that prop's `words`; `holds` (planned still frames, `[[f0, f1]]` inside the shot, both ends
  included); `exempt` (not-slide exemptions, `{check: "ocr"|"rectangle"|"depth"|"static", reason, region?}`).
  Leave `prompt` out until step 4 writes it: the kit's `lint.card` refuses a prompt that is not one string.
- `prohibited`: what must not appear. It is for the checkers and reviewers; it never goes into a prompt as words.
- `route` (`A` Cycles, `B` H3, `C` Omni first/last frame, `E` hybrid, `2D`), `takes`, `order`.

## Craft defaults (apply unless the card says why not)

- Lenses: 24–28 mm for space or unease, 35 mm neutral, 50 mm intimate, 85 mm and longer to isolate. One lens per
  sequence unless the change is the point.
- One move per shot, with a reason: push in for a realisation, pull out for isolation, static for control. Handheld
  only when the story is instability.
- Medium close-up headroom 5–10% of frame height; lead room on the side the subject faces; three depth layers.
- Keep one side of the line in a scene. A subject leaving frame left enters the next shot frame right.
- Warm practical against cool ambient for people; key-to-fill 4:1 when a face must read, 6:1 to 10:1 for night.
- Average shot 3–4 s; a generated shot needs 1 s of handles each side, so route B is 2–13 s on screen and route C
  1–8 s.

## The loop

Kit commands (`sheets <kind>`, `picture`, `not-slide`, `audio-sheet`) run as `sandbox.run {runtime: "python",
entry: "studio_main.py", argv: [<command>, "spec.json"]}` with the studio kit sent as inputs (`kit.kit_inputs()`,
uploaded once per kit version; see `docs/agents.md#the-studio-kit`). Image and video services are outside the image and paid: one owner
approval covers a stated budget.

1. **Write** one card per shot, in film order, from the script's scenes and `beats.json`. Each withheld item in
   `beats.json` must be withheld by the card too (out of frame, out of focus, or behind something).
2. **Lint the numbers.** Put `card_lint.py`, `targets.json`, the cards and `props.json` in the call and run
   `sandbox.run {runtime: "python", entry: "card_lint.py", argv: ["targets.json", "shots/", "props.json"]}`.
   Read `out/report.json`. Check ids, all blockers:
   `card.schema` (every field above, the enums and the `S<nn>` id; a malformed card fails here and is left out of
   the later checks, and the report is written anyway), `card.carrier`, `card.duration` (each scene's cards within
   ±2% of the script's timed scene), `card.route_length` (duration plus both handles: route B 4–15 s, route C
   3–10 s; routes A and 2D have no handles), `card.axis`, `card.one_action`, `card.beats`, `card.silence`,
   `card.light`, `card.depth`, `card.diegetic`, `card.titles` (≤ 1 title, ≤ 1 credit, < 8 s),
   `card.cost` (USD for routes B, C, E with handles and takes, within `budget_usd`), `card.machine` (Cycles hours at
   60 s a frame, the `blender.render` 1080p estimate, within `machine_hours_cap`), `card.shot_cap`.
   Prices come from the providers' current pages, read on the day; write them in `targets.json` with the date.
3. **Lint the rule.** Run the kit's `not-slide` on every card with `props` and `cards` (`lint.card`, `lint.budget`,
   and `lint.prompt` once step 4 has written prompts); see `render-studio-frames-are-film` for the spec.
4. **Translate** each card for its route, using `prompt_skeleton.md`, into the card's `prompt`:
   - Route A: the previs builder reads the card directly: `camera.data.lens`, `sensor_width = 36`, `move` and
     `move_detail` as keyframes over `duration_frames`, lights from `light_kit` (colour from a Blackbody node at
     `kelvin`).
   - Route B (MiniMax H3, outside the image, paid): name the move only if no reference video carries it; give each
     reference image a role; whole seconds, 4–15 s. The `h3-prompt-writing` skill, where installed, has the grammar.
   - Route C (Gemini Omni, outside the image, paid): first and last frame from the anchors, 3–10 s. Omni takes no
     negative prompt, so write the prohibited list as positive facts ("one unbroken shot, the camera stays on its
     tripod"). Its audio is stripped; sound comes from the cue sheet.
   - Route 2D and HyperFrames: the page reads the card; `lint.dom` applies.
5. **Fix and repeat** until the lint report has no failed blocker, then go to the gate.

## The gate

Numbers first: `checks/shot_cards/report.json` must show `blockers_failed: []`, and every not-slide lint must pass.
Then one batched ballot of three voters from different model families (the kit's `votes.plan_ballots`, rubric
mode). Reviewers are shown each scene's cards as text beside `beats.json` and the script scene, never pictures.
Criteria, 1–5: `carrier_carries` (would this carrier, alone, deliver the beat's "seen" and "heard"?),
`withheld_kept`, `coverage` (can the edit cut the scene from these shots?), `one_idea` (one action, one move).
Pass: 2 of 3 voters with every criterion ≥ 4. On fail: two retries with the voters' cited notes, then bounce to the
script (`fix.earliest_stage: "script"`) if the scene cannot be covered at its timed length.

## Rules

- **Durations come from the script's timed read.** Cards that sum past ±2% mean the picture and the dialogue
  disagree; fix the cards or reopen the script, never stretch in the edit.
- **One move, one action, one key.** Video models and reviewers both fail on compound shots; split the shot.
- **Prices and limits are data, not memory.** They change; the lint reads them from `targets.json`.
- **The prohibited list never enters a prompt as banned words.** Naming a thing makes a model draw it, and the
  not-slide lint bans the words.

## Worked example (storm front, scene SC2)

Script SC2 is timed at 11.2 s. Cards (`example/shots/`): S07 WS 24 mm `static`, route C, 96 frames plus 24-frame
handles, 2 takes; S08 MCU 50 mm `push_in` (`0.4 m over 4 s`), route A, 96 frames, hold 60–95, kit `night_practical`
at `key_to_fill: 6`, `light_change` (the beam halts), a silence 1.5–4.0 s where the wind drops out, `colour_target`
`S08`; S09 ECU 85 mm static, `axis_side: "on"`, route A, 72 frames. Lint: cards 264 frames = 11.0 s, −1.8% (passes
±2%); S07 needs (96 + 2 × 24) / 24 = 6 s on route C (inside 3–10); cost 0.07 USD/s × 6 s × 2 takes = 0.84 USD;
Cycles 168 frames × 60 s = 2.8 machine hours. All 15 blockers pass. Planted faults: S08 on side B gives `card.axis`;
S08 with `silences: []` gives `card.silence`; S07 at 240 frames gives `card.duration` (17.0 s against 11.2),
`card.route_length` (12 s on route C) and `card.beats`; a card with no `id` fails `card.schema` and the rest still run.

## Do not

- Do not write "cinematic", "epic" or a brand or franchise to imitate: write lens, light and layers.
- Do not leave `move_reason` or `motivated_by` empty or as "for drama".
- Do not plan a route B or C shot longer than its limit; split it, or move it to route A.
- Do not put shot codes, numbers or timings into a prompt; they stay in the card.

More in this folder: [`field-notes.md`](field-notes.md) (notes from published guides).

Procedure in the world tree: `procedure.md` beside this page.
