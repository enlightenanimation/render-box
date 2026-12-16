---
name: render-pipeline-live-action-film
description: The full ordered pipeline for a live-action film made from camera footage, from script breakdown, schedule and shot list through the workflow plan, the shoot's data and take logs, dailies, the offline edit, conform from camera originals, the mix and delivery. Load it when a person brings or plans filmed footage for a short, a scene, a series episode or a branded film; load render-pipeline-vfx-shot for its effects shots and render-box-social-short-with-captions for a quick social cut.
---

# Live-action film: the pipeline

Picture and sound are filmed by a crew; Render Box plans the shoot on paper and in previs, processes and checks
what was filmed, cuts it, rebuilds the cut from the originals, mixes and delivers. Eight stages, each a **round of
work on one world** (`render-box-worlds`): write source, run, measure, hand on only what passed. Read `render-box`
and `render-box-worlds` first.

**What the harness does, and what the crew does.** The harness writes the breakdown, schedule, shot list, previs
and workflow plan; on the shoot it keeps the data log and checks copies; afterwards it does dailies, the edit, the
conform, the mix and delivery on the footage given. It never reports a scene as shot because a plan exists. A shot
that cannot be filmed may be made instead (a generated insert, a rendered plate): that shot then follows the route
its maker's skill names and is marked as made, not filmed, in the edit.

**Owner rule: frames are film, not slides** (`render-studio-frames-are-film`): titles and credits only, under the
router's limits; slates, burn-ins and reports stay on proxies and evidence.

**Styles.** A live-action film carries its look from the workflow plan to the grade: read the chosen style's file
(`docs/styles/<style-slug>.md`) at `workflow` (the look in dailies) and again at the grade.

## Stage order

| # | Stage id | Writes | Skill or file | Check that ends the round |
|---|---|---|---|---|
| 1 | `prep` | breakdown, schedule, `shots/<id>.json`, call sheets, previs | [stages/prep.md](stages/prep.md) | every scene in a day; every setup on a card |
| 2 | `workflow` | `workflow.json` memo, dailies look, test results | [stages/workflow.md](stages/workflow.md) | test footage through the whole dailies path |
| 3 | `shoot-<day>` | data log, take log, copies verified | [stages/shoot.md](stages/shoot.md) | every card copied twice and verified before reuse |
| 4 | `dailies-<day>` | editorial and review proxies, synced sound, report | [stages/dailies.md](stages/dailies.md) | technical check and the day's report complete |
| 5 | `edit-r<n>` | `edit/r<n>.otio`, cut list, picture lock | `render-studio-edit` | its round checks; lock signed by the owner |
| 6 | `conform` | timeline relinked to camera originals, comparison | [stages/conform.md](stages/conform.md) | conform against the offline reference, frame for frame |
| 7 | `mix` | dialogue, music, effects stems, master | `render-studio-mix` | its blockers at the delivery's loudness target |
| 8 | `grade-deliver` | graded masters, textless, QC report | `render-studio-grade-deliver` | every check rerun on the delivered bytes |

Effects shots leave after `edit` lock for `render-pipeline-vfx-shot` (its `breakdown` reads the locked cut) and return
before `conform`.

## Stage skills

The index's stage skill for each stage id (the shared skill holds the method; the rows and stage files above hold
what this kind adds): `prep` → `render-box-planning`; `workflow` → `render-box-cinematic-short`; `shoot` → `render-box-cinematic-short`; `dailies` → `render-studio-review`; `edit` → `render-studio-edit`; `conform` → `render-box-cinematic-short`; `mix` → `render-studio-mix`; `grade-deliver` → `render-studio-grade-deliver`.

## How a round runs

1. **Read** the stage file or skill, the style page, and the previous stage's approved files only.
2. **Write targets first** in `look.md`: the check and its limit for this round.
3. **Make** with the operations the stage names; the smallest whole thing first (one scene through dailies before
   a whole day; an assembly before a fine cut).
4. **Measure**; a fail names its cause and the next change, and the round reruns.
5. **Hand off** only the Writes files; notes go back to the stage that owns a file.

## What travels through every stage

- **Clip identity**: camera roll and clip name, source timecode and sound roll, unique across the whole show; it is
  what makes relinking, sync and effects pulls possible.
- **The camera and colour path** from the workflow memo: capture format, frame rate, framing lines, the dailies look
  as a transform, never baked into the originals.
- **The shot cards** from prep, which the edit and the effects breakdown read.
- **Loudness and delivery specs** written at workflow, checked at mix and delivery.

## Rerun rule

A changed workflow memo before the shoot reruns the test; after it, only dailies. A recut reruns conform for the
changed events, then mix and delivery. A replaced effects shot reruns conform for that event only.

## Stages a practitioner source does not yet cover

No practitioner source read covers casting, directing actors or picture lock as a sign-off; development is outside
this skill. Marked in [SOURCES.md](SOURCES.md).

## Ask the index when unsure

- "How do I sync production sound to picture by the words spoken?"
- "How do I check an edit's cuts against a cut list?"
- "How do I set a mix to a loudness target with a true-peak limit?"

## Hosted

Hosted: the maker line waits for the frontier-first decision. Meanwhile every stage runs on the open engine with
the operations named in its file.

Read [lessons.md](lessons.md) before the first round; add a line when a run teaches something this skill missed.
