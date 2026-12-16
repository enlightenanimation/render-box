---
name: render-pipeline-cut-out-2d
description: Make a cut-out or rigged 2D animated film on Render Box in the order a puppet-animation studio works - brief, script, design, storyboard, animatic, puppet build and rig, animation by poses and keys with lip sync, compositing, edit, sound, grade and delivery - each stage a round on one world that ends on a measured check. Load it for rigged 2D cartoons, paper cut-out and vector puppet shorts and talking-character series; frame-by-frame drawn work has its own pipelines.
---

# Cut-out and rigged 2D animation

The characters are puppets: each is drawn once as parts on layers (head, torso, upper arm, forearm, hand, mouths,
eyes), each part turns about a pivot, and the motion is keys on those parts, so a character looks the same in every
shot and an action costs keys, not drawings. Mouths, hands and turns are **swaps** (a different drawing on the same
part), not deformation. Read `render-box-worlds` for worlds and calls, `render-studio-frames-are-film` for the owner
rule (frames are film, not slides), `render-box-rigged-character-and-motion-cycle` for the puppet rig and cycles, and
the style page that fits (`docs/styles/2d-cut-out-and-rigged-puppet.md`, `docs/styles/flat-vector.md`,
`docs/styles/paper-collage-clay-and-stop-motion.md` for a paper look); their Production lines (thread
pipeline-styles) say what the look changes per stage. The pipeline row is `cut-out-2d` in the docs index.

## How to run it

Each stage is a **round**: open the world, make the stage's files, run its check, commit only when it passes; a
failed check sends the work back to the round that made the fault (`docs/loop.md`). The world keeps the source:
layered drawings (`.ora`), the rig, the curves (`.curves.jsonl`), the voice takes and the transcript. Renders are
derived; rebuild them from source, never edit them.

**Hosted.** Where a row says "frontier first", follow `render-box-generators`, section "Hosted: frontier first": one
shot on a frontier model chosen live with `gen_models`, judged by the same check, then edit or repair, then replace
with the open route. Puppet motion stays on the open route: no generator keeps a rig's parts and pivots.

## The rounds

| # | Stage id | Makes | Skill or file | Ends on |
|---|---|---|---|---|
| 1 | `brief` | brief, premise, length, delivery | `render-studio-brief` | brief lock |
| 2 | `script` | script to time, one speaker a line | `render-studio-script` | read time fits the runtime |
| 3 | `design` | turnaround and model sheet per character, mouth and hand sheets, style frame | `render-studio-look-dev` | look lock |
| 4 | `storyboard` | a board per shot | `render-studio-storyboard` | every shot boarded, slide question passes |
| 5 | `animatic` | boards cut to the scratch voice | `render-studio-animatic` | runs at the target length |
| 6 | `rig` | layered puppet, rig, swap libraries | `stages/rig.md` | rest pose equals the drawing; stress poses open no hole |
| 7 | `animation` | keys, lip sync, follow-through, holds | `stages/animation.md` | lip-sync and hole checks; dailies |
| 8 | `compositing` | puppets over sets, camera, shadows | below | dailies check per shot |
| 9 | `edit` | shots in order, picture lock | `render-studio-edit` | `measure.cuts` against the cut list |
| 10 | `sound` | final voice, score, effects, mix | `render-studio-mix` | loudness and true peak at target |
| 11 | `grade-deliver` | one grade, the masters | `render-studio-grade-deliver` | `media.verify` on every file |
| 12 | `review` | each version approved or sent back | `render-studio-review` | a signed note per version |

## What cut-out work changes in the shared stages

**2 script.** Name the speaker on every line: lip sync and the turn clock read it. Record the scratch voice per line
as its own take; the animatic is cut to these takes.

**3 design.** Design for the cut: joints that overlap (round ends on limbs, a collar over the neck) so a turn hides
the seam; a front, three-quarter and side view of the head when the character turns; a mouth sheet of the nine
shapes `face.visemes` uses (A closed for M B P, B teeth, C open, D wide, E round, F pucker, G F-V, H L, X rest),
or the six it folds them into; a hand sheet (open, fist, point, hold). *Hosted:* frontier first for the character
sheet and the turnaround (a 360 turnaround video, then pick the views), then split into parts in round 6.

**4 storyboard / 5 animatic.** Board with the model sheet's views only: a view the rig lacks is a design job now,
not a surprise in animation. The animatic carries each line's take on its own clock (`audio.dialogue_time`), so
animation starts from the final timing of every line. Practitioners budget a shot as a start hold of about 15 to 20
percent, the action 55 to 65, an end hold 15 to 25, and give each shot its frames from the film's cut points, not
by rounding each shot on its own (rounding drifts the total).

**8 compositing.** Sets are flat paintings or vector art drawn larger than the frame where the camera pans; the
puppet stands on the set's ground line (`ground_y` in the rig) with a soft contact shadow under the feet. What stays
still may be painted by an image model; what moves is a puppet part (practice: paint what stays still, rig what
moves). Shadows sit on their own layer, multiplied, from one light direction; a puppet
that fades fades as one layer, never part by part (its parts would show through each other). Composite with `ffmpeg.run` (overlay of the puppet clip over the set, the camera as a crop or scale move).
Check per shot: `measure.visual` of the first frame against the board (same staging), feet on the ground line in
every contact frame (`motion.json`'s contact points from `puppet.render`), and `cut_check.py limits` on the
shot's `motion.json`.

**10 sound.** Final takes replace the scratch ones line for line; if a final take's timing differs, round 7 reruns
lip sync from the new transcript, never by shifting the mouth curve. *Hosted:* speech, music and effects frontier
first, judged by the same mix checks.

## Usual failures

- A joint opens a gap when a limb turns past its overlap. Fix in the drawing (rounder joint, more overlap) or set
  `limits` on the part; never paint the gap over in compositing.
- A mouth slides between shapes, or rests on M, B and P. Mouths are swaps keyed as sprites from the viseme frame
  table; never a smooth scale, never folded through one jaw channel.
- A turn squashes a front drawing sideways. Turn by a view swap (`sprite` key), on a cut or behind an anticipation.
- Everyone freezes while one speaks. Listeners blink at their own times and glance at the speaker.
- Feet slide on a walk. The root travels with the walk's own step length (`follow` a motion joint), not a tween.

**12 review.** Look at each shot's first, middle and last frames, then play its action at full speed: parts that
merge, appear or vanish show there. Fix first the one fault that most hurts understanding.

## Files

`stages/rig.md` and `stages/animation.md` are this kind's own stages; `cut_check.py` holds the hole and lip-sync checks. Lessons
are in `lessons.md`, sources in `SOURCES.md`.

Practice by stage, as practitioners publish it (what they do, what goes wrong, the checks they use): `practice.md`.
Every stage has three or more practitioner sources, listed by stage in `SOURCES.md`.

Proof piece (14 Dec 2026, open engine on a CPU machine): a 9.7 s talking puppet from a layered drawing. Rest pose
equals the drawing; stress poses open no hole; lip sync off rest on 94.5% of spoken frames and at rest on 100% of
pauses, at most 10 mouth changes a second; every joint inside its screen-angle limits; held on twos;
`media.verify` passes on the delivered file with its voice.
