---
name: render-pipeline-commercial
description: The whole advertising production, stage by stage - brief and creative, script and boards, pre-production book, production (render or shoot), edit, sound, grade, versions and cutdowns, client approvals - as rounds of work on one world, each round ended by a measured check, with every claim and price traced to the client's facts. Use it for "a 30-second TV spot with 15 and 6 second cutdowns", "a brand ad from script to delivery", "an advert campaign in three aspect ratios", "board and produce a commercial for our launch". Not for one product film from one scene, a software walkthrough, a fundraising film or a presenter to camera.
---

# Commercial: the advertising pipeline

A commercial sells one message in a fixed length, to a client who approves each step, and ships as a family of
versions. This skill gives the order of the stages, what each stage takes and hands on, the operations and the check
that ends each round. Where a stage already has its own skill it is named, not repeated.

The product film itself (orbit, macro, pack shot) is `render-box-product-ad`, the kind's lead skill. Send a software
walkthrough to `render-box-app-and-website-demo`, a fundraising film to `render-box-investor-pitch-film`, a person to
camera to `render-box-talking-presenter`, a vertical clip with word captions to
`render-box-social-short-with-captions`.

## How to run it

- **One world, rounds of work.** Keep every source in one project world (`render-box-worlds`). Each stage is one or
  more rounds: change the source, render once, judge against the parent, keep or branch. A failed check sends the
  work back to the stage that made the fault (`docs/loop.md`).
- **Facts are fixed.** The client's product facts, claims, prices and logo are inputs, never generated; every super is
  checked against them.
- **The style.** Read the style page (`docs/styles/<style-slug>.md`) at the boards and again at production; its
  Production section says what that style changes at each stage.
- **Hosted.** On the hosted service, where a stage below names a maker, follow the generators skill's frontier-first
  rule (`skills/render-box-generators/SKILL.md`): one shot on a frontier model, judged by the stage's own check, then
  edit, then the code route. Product shape, label art, logos, prices and claims stay code first.
- **Frames are film.** Every board and shot is a frame of the film (`render-studio-frames-are-film`).

## The stages

| # | Stage (id) | Skill | Ends when |
|---|---|---|---|
| 1 | Brief and creative (`brief`) | `render-studio-brief` | one message, the lengths and the claims written; treatment approved |
| 2 | Script and boards (`script`) | `render-studio-script`, `render-studio-storyboard` | each length's script reads to time; client and legal approve the board |
| 3 | Pre-production (`ppm`) | `stages/ppm.md` | the pre-production book signed |
| 4 | Production (`production`) | `render-box-product-ad` | product renders match the true colour and shape |
| 5 | Edit and conform (`edit`) | `render-studio-edit` | picture lock: cuts match the list; runtime exact |
| 6 | Voice, score, effects and mix (`sound`) | `render-studio-mix` | loudness and peak at the delivery target; every line checked |
| 7 | Grade, master and deliver (`grade-deliver`) | `render-studio-grade-deliver` | grade within the look's ranges; every file decodes |
| 8 | Versions and cutdowns (`versions`) | `render-box-templated-batch-video` | each version runs to its length and passes its checks |
| 9 | Client approvals (`review`) | `render-studio-review` | final client sign-off |

## Each stage

**1. Brief and creative.** Takes the client brief and product facts. Makes `brief.json` and a treatment: one message
in simple words, the audience, the hero length and every cutdown (30, 15 and 6 seconds is a usual family), the
aspect ratios, the claims with their source, the call to action. Check: every claim has a source the client gave;
lengths and ratios are named; the client approves the treatment. Failure: saying too much in one ad.

**2. Script and boards.** Takes the treatment. Makes one script per length (picture beside voice, in two columns) and
one board frame per shot. Settings: the brand or product seen in the opening seconds and kept present; the call to
action both on screen and in voice; for a vertical placement, the offer within 3 seconds. Operations: `svg.render`,
`board.from_previs`, `image.sheet`; the animatic with `story.compile`, `media.concat`, `measure.cuts`. Check: each
script's read time fits its length; `measure.layout` passes on every board frame that carries a super; client and
legal approve. Hosted: image from references.

**3. Pre-production.** Planning method: `render-box-planning`; the kind's own book: `stages/ppm.md`. Takes the approved board. Makes the pre-production
book: product assets, hero shots, sets or locations, voices, music, the schedule. Check: every asset the board needs
is listed with its source; the client signs.

**4. Production.** Takes the book and the product assets. Makes every board shot and the product hero shots, from a
real model of the product. Operations: `blender.render`, `material.synth`, `cad.build`, `web.capture` for type and
graphic scenes; `video.lip_sync` only on a consented face. Check: label art and brand colours match the references
(`measure.visual` on the pack shot against the supplied art; `measure.grade` against the brand swatch); no visible
noise in glass or liquid. Hosted: video from references; image from references (the pack shot stays a render).

**5. Edit and conform.** Takes the animatic and finished shots. Replaces the animatic shot by shot and locks the hero
length. Operations: `media.concat`, `video.transition`, `measure.cuts`, `media.probe`. Check: `measure.cuts` matches
the cut list at `tolerance_frames` 1; the runtime is exact to the frame (a 30-second spot is 30 seconds); the pack
shot holds at least 1.5 seconds.

**6. Sound.** Takes the locked cut and the scripts. Makes the voice, the score to the cut, the effects, the mix.
Operations: `audio.speak`, `audio.line_check`, `score.from_cuts`, `sound.cues`, `sound.design`, `mix.build`,
`audio.loudness`, `sound.measure`. Check: every line heard back against its script (`audio.line_check`); loudness at
the delivery target (`mix.build` profile `broadcast` for television, `social` for social), true peak within it.
Hosted: speech; music; sound effect.

**7. Grade, master and deliver.** Takes the mixed cut. Makes the graded master. Operations: `video.grade`,
`video.grade_match`, `measure.grade`, `media.transcode`, `media.verify`. Check: `measure.grade` within the look's
ranges and the brand colours held; `media.verify` decodes at the listed size, rate and length.

**8. Versions and cutdowns.** Takes the hero master and the board. Makes each shorter length from its own script, not
by trimming the hero, and each ratio re-laid from the source; one record per version. Operations: `web.capture` or
`blender.render` per ratio, `video.reframe` only for filmed footage, `media.transcode`, `measure.cuts`,
`measure.layout` with `safe_zone`. Check: each version runs to its length; supers inside the platform's safe zone;
`media.verify` on every file.

**9. Client approvals.** Runs across all stages: treatment, board, book, offline cut, mix, each version. Operations:
`media.evidence`, `video.frames`, `measure.visual`. Check: every note closed on a named version; final sign-off.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Supers and prices | `measure.layout`, the claim sheet | every super legible, inside the safe area, equal to the client's facts |
| Runtime | `media.probe`, `measure.cuts` | each length exact to the frame; cuts within one frame |
| Pack shot | the cut list | held 1.5 s or more |
| Mix | `mix.build`, `sound.measure` | the profile's loudness and true peak |
| Files | `media.verify` | full decode; size, rate and length as listed |

## Ask the index when unsure

- "How do I render a pack shot that matches the label art exactly?"
- "Which safe zone do supers keep in a vertical ad?"
- "How do I solve the music's tempo from a locked cut?"

Sources and lessons: `SOURCES.md` and `lessons.md` beside this file.
