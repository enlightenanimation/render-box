---
name: render-studio-look-dev
description: Lock a studio film's look before any board is drawn - a style preset (palette hex, outline and shadow rules, materials, motion language, signature features), character turnarounds and expression sheets, location plates and a per-scene colour script with numeric targets - measured for palette distance, silhouette overlap and colour targets, then voted. Load it after shot cards and before boards, previs or anchors.
---

# Look development

**Stage 6, id `look-dev`.** From `render-studio-shot-cards` (passing cards); hands to `render-studio-storyboard`.

Look development decides what the film looks like once, as data, so every later picture is checked against the same
numbers instead of re-described in every prompt. Read `render-studio-frames-are-film`: the location plates are film
frames and must pass the not-slide check. Character sheets are reference, not film; they never appear in the cut.

## Inputs

- `brief.json`, the bible (`characters` with `states[]`, `props.json`, `world_rules.json`), `beats.json`, and
  every `shots/<id>.json` (sizes, lenses, palette tokens, colour targets, routes).

## What it writes

- `look/style_preset.json` (`studio.style_preset.v1`, template `style_preset.template.json`): palette hex, outline,
  shadow, materials, motion language, 3–5 signature features, and the four prompt parts every later prompt reuses
  word for word: output spec, technical route, creative seed, signature features.
- `look/characters/<char>/front.png`, `three_quarter.png`, `profile.png`, `back.png`, `expr_<state>.png` (one per
  bible state), `wardrobe_<state>.png`, and `<char>.json` (model, version, seed, reference sha256s, prompt).
- For a character that is not a body (a light, a voice, a machine): `look/characters/<char>/behaviour.json`, its
  hue, intensity and motion per emotion, with one frame per state, instead of turnarounds.
- `look/locations/<loc>/wide.png`, `reverse_a.png`, `reverse_b.png` and `<loc>.json`.
- `look/colour_script.json` (`studio.colour_script.v1`, template `colour_script.template.json`): per scene, 3–5
  tokens, the signature tokens, numeric targets (luma p2, luma p98, hue median) and the light (kelvin, key to fill);
  per shot, overrides; and `targets`, one `{luma_p2, luma_p98, hue_deg}` per card `colour_target` (luma in levels
  0 to 255, `hue_deg` null for a neutral grade), which is what the kit's `picture` reads.
  `look/colour_script.png`: one tile per scene, built with `sheets contact`.
- `look/changes.jsonl`: one line per change, `{field, from, to, why, report_sha256}`.
- `checks/look_dev/*.json`: the measurement reports.

## The loop

Kit commands (`sheets <kind>`, `picture`, `not-slide`, `audio-sheet`) run as `sandbox.run {runtime: "python",
entry: "studio_main.py", argv: [<command>, "spec.json"]}` with the studio kit sent as inputs (`kit.kit_inputs()`,
uploaded once per kit version; see `docs/agents.md#the-studio-kit`). Image and video services are outside the image and paid: one owner
approval covers a stated budget.

1. **Write the preset** from the brief and the bible. Name it with your own word, never after a studio, a film or
   an artist. Write signature features as things a reviewer can see in one frame.
2. **Write the colour script** from `beats.json`: one scene, one feeling, one strip. Targets are per scene and per
   shot, never global limits: a power-cut night may sit at luma p2 = 0, a lamp may be the brightest thing at p98.
   Night interior with one practical, starting values: key 2400–2800 K at 1–2 m, cool fill 6500–9000 K at 2–5% of
   key power, key to fill 6:1–10:1 (4:1 where a face must read), average display luma 0.12–0.22.
3. **Make the sheets, one view per call.**
   - Generated characters (routes B, C): an image model behind the generation gateway, outside the engine (no
     engine operation makes images; paid, about 0.03–0.13 USD an image at 1K to 2K, unverified, check the price
     page). Record each call's `provider`, `model` and `provider_job_id` in the stage receipts
     (`pipeline/stages/<id>.json`, `studio.stage.v1`) and in `<char>.json`. Front view first, from the preset's
     four parts plus the bible's description; then each other view with the front as the character reference, same
     seed and same neutral grey ground. Expressions and wardrobe states the same way. Give each reference a role in the prompt.
   - In-engine characters and sets (routes A, E): freeze the geometry in one `.blend`; style is a swap of materials,
     lights and render settings only. Render the four views as one `blender.preview` call with `items` (16 samples),
     then keepers with `blender.render` (128 samples, `denoise: true`).
   - Location plates: wide plus two reverses at the lenses the shot cards use, lit as the colour script says.
4. **Measure** (all on the call's own inputs, all written to `checks/look_dev/`):
   - Masks: `image.remove_background` on each front view (RGBA cutouts).
   - `sandbox.run {runtime: "python", entry: "look_measure.py", argv: ["silhouette", "sil.json"]}`: check
     `look.silhouette`, every pair of characters below IoU 0.6 after scaling to the same height.
   - `argv: ["palette", "pal.json"]` with `pal.json` = `{scene: <that scene's entry from colour_script.json, copied
     whole>, images: [...]}`, so `tokens` and `signature` are read as the colour script stores them: `look.palette`,
     every colour cluster holding 5% or more of the frame within delta E 12 (CIE76) of a token, and every signature
     token present.
   - Plates: the kit's `picture` command (`studio.picture_in.v1`: `video`, `fps`, `shots: [{card, first_frame}]`,
     `colour_script`), checks `colour_luma_p2:<shot>`, `colour_luma_p98:<shot>` and `colour_hue:<shot>` (luma
     within 12 levels, circular hue median within 20 degrees of the card's target). Then `not-slide`.
   - For identity across views, compare matched crops against the locked reference with `measure.visual`,
     `expect` set to `match` and `lanes` set to `["ssim", "dino"]`. Review weak DINOv2 matches beside their
     pixel scores. Keep the identity vote on the crop sheet. `image.detect {image, labels: ["the keeper"]}` writes `out/detections.json`
     (`{image, size, detections: [{box: [x0, y0, x1, y1] in pixels, score, label}]}`); pass the top box of each to
     `sheets crop`, with all views and expressions side by side.
5. **Adjust one variable at a time** and log it in `look/changes.jsonl`. Check it with
   `argv: ["changes", "ch.json"]` (`{changes: "look/changes.jsonl", from_line: <first line since the last gate>}`):
   `look.one_variable` fails when a line's `field` names more than one preset field or sheet prompt line.
   Re-measure only the sheets the change touches. Bump `version`.
6. When every check passes, set `locked: true` and go to the gate. After the lock, a preset change reopens this stage
   and the driver reruns every board, anchor and shot downstream.

## The gate

Numbers first: `look.silhouette`, `look.palette`, the `picture` colour checks and `not-slide` (plates only) must all
pass; `look.one_variable` must hold for every change since the last gate. Then one batched ballot of three voters
from three model families. Reviewers are shown, per character, the crop sheet of all views and expressions; per
location, the three plates side by side; the colour-script strip beside `beats.json`; the preset as text.
Criteria, 1–5: `same_character` (every view and expression is one person, same proportions and costume),
`style_match` (each signature feature visible where it should be), `one_place` (wide and reverses read as one
location), `arc` (the strip's colour moves with the beats). Pass: 2 of 3 voters, every criterion ≥ 4.
On fail: re-sheet only the failing character or location, two retries; a character that fails `same_character`
twice gets stronger references (more views, a fixed seed) or, off the critical path and only with the owner's yes, a
LoRA trained on an outside GPU service.

## Rules

- **Lock the look as numbers.** A reviewer's "warmer" is not a target; a hue median of 25–45° is.
- **One variable per change.** Two changes at once leave you unable to say which one fixed or broke the frame.
- **Tone-map once.** Cycles frames go through AgX once at output; generated frames are display-referred already and
  never go through AgX or an inverse tone map. Match them in display space.
- **Sheets are one frame per call.** A generated multi-view grid invents panel borders and drifts between views.

## Worked example (storm front)

Preset `salt-glass` v3, scene SC2 tokens `storm_slate #2E3A4A`, `sky_grey #5C6E82`, `beam_amber #E8A13A`.
First pass: keeper against her brother, silhouette IoU 0.71 (fail, both in short coats, hoods down). One change
logged (`field: "characters.brother.wardrobe"`, `look.one_variable` passes): brother's coat becomes a long oilskin
with the hood up. IoU 0.52: pass. Lamp-room wide plate, palette: three
clusters (61% at delta E 4.8 from storm_slate, 22% at 9.6 from sky_grey, 8% at 6.1 from beam_amber): pass.
Colour for SC2 (`targets.SC2`: p2 4, p98 198, hue 212°): measured p2 3, p98 199, hue median 208°: all within 12
levels and 20°, pass.
Not-slide on the plate: the window grid hits `rectangle` (13%), 0 slide votes, `checks_hit` 1: pass. Vote: 5/4/4,
4/4/5, 4/5/4 on the four criteria: pass, preset locked.

## Painted and anime looks on moving pictures

- Paint frames one at a time, then run `video.steady_style` with the plain frames as `source`: the paint follows the surface instead of flickering. Read `flicker_before` and `flicker_after` in its `steady.json`.
- An anime face's moving shadow: paint 3 to 8 shadow masks on the face's UV layout, one per light angle, and run `image.shadow_threshold`; the face shader steps on the map's value against the light's angle.
- Limited animation: `motion.step` holds a `face.json` or `.curves.jsonl` on twos (`hold: 2`) and snaps mouth shapes with `levels`.
- Drawn effects to lay over a plate: `image.anime_fx` draws speed lines, focus lines, an impact flash or sparkles as frames held on twos; `image.ink_flow` drops ink into still water for a sumi or watercolour sequence (run `image.watercolour` on its frames for paint).

## Do not

- Do not write a style as a franchise, studio or artist name; write the palette, light and features.
- Do not change geometry to change a style; build it once, swap materials and light.
- Do not judge colour by eye; run the numbers and show the reviewers the strip.
- Do not let a character sheet or contact sheet into a shot; sheets are evidence.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Write the preset on trunk** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: `look/style_preset.json` named with our own word and `look/colour_script.json` one strip per scene · search: "look development", "colour script"
2. **Two looks as branches** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_branch {world_id, name}` twice, `look-a` and `look-b`, each changing the preset only · check: both keep the colour script's per-scene targets · search: "style preset", "look options"
3. **Make the sheets, one view per call** · ops `blender.preview`, `image.anime_fx`, `image.watercolour` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: each sheet renders from the branch's preset alone · search: "character sheet", "look sheet"
4. **Measure** · ops `measure.visual` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every check under `checks/look_dev/` passes on the branch · search: "look checks", "palette measure"
5. **Compare and promote** · ops `measure.visual` · world `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` between the two branches' sheets, then `world_promote {world_id, branch, if_head}` · check: the vote picks one look; one variable a change is logged in `look/changes.jsonl` · search: "compare looks", "look vote"
6. **Gate and lock** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` writes `pipeline/stages/<id>.json` and `pipeline/gates/<id>.json`, then `world_tag {world_id, version, name, checks}` names the gated version · check: the preset carries `locked: true`; a later change reopens this stage · search: "look lock", "look gate"
### Assemble by merge
Nothing is assembled from parts: one look is chosen. Plates and sheets for many characters may be made on per-character branches owning `look/sheets/<char>*` and merged in any order; images never merge, so two branches writing one sheet is an `escalate`.
### Branch to compare
Branch two looks from the colour script's version; render both with the same op and params; `world_render_diff` shows where they differ; the vote picks; `world_promote`.
