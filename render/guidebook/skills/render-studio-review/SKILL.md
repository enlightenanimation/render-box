---
name: render-studio-review
description: Run dailies and reviews for any production - versions shown at a fixed rhythm, notes recorded against shot and version, approvals that release work to the next stage, client rounds and proofs - so no unapproved version feeds a later stage. Load it in every pipeline: it runs beside the shot stages of films and VFX and as the client round of commercials, motion graphics, print and data desks.
---

# Review and dailies

**Pipeline stage `review`** in every page of `docs/pipelines/`; in a film it runs alongside layout, animation,
lighting and compositing rather than after them, and in print it is the proof stage.

A review answers one question per version: approved, or noted and sent back to the stage that made it. Everything
else here serves that answer: the right version in front of the right person, the note tied to a frame, and the
decision written where the next stage reads it.

## Before the session

- Collect the versions due: each one a file with its shot (or page) name, version number, frame range and colour space.
  For studio review, proxies (MP4 or MOV) or stills with a slate as the first frame.
- Order the list the way the work flows (by sequence and shot), and put shots that block others first.
- Attach what the reviewer compares against: the board, the previous version, the reference.
- Make the proxies with `media.transcode` and burn the slate with `ffmpeg.run`; check them with `media.verify`.

## During the session

- Show each version once at speed, then step through what the note is about.
- Record every note against shot, version and frame, with who said it; one decision per version: approved, or
  noted (with the stage it goes back to).
- Keep measured checks beside the opinion: a version that fails its stage gate (the gate column of its pipeline page)
  is noted before anyone discusses taste. `measure.visual` shows the difference from the previous version.

## After the session

- Write `review/<date>.json`: for each version, the decision, the notes and the frame numbers.
- An approved version is the only one the next stage may read; record its file hash with `media.evidence`.
- Send notes to the stage owners the same day.

## Client rounds and proofs

Commercials and motion graphics hold reviews at board, offline cut and online; print holds proofs. The same record
applies: the version the client saw, the notes, the sign-off, and which round it was. A round that changes the brief
goes back to the brief stage, not to the edit.

## Failures

- A proxy made for review is taken into the conform as if it were final: deliver from the approved source files,
  never from review media; the version record names both.
- Notes with no frame or version attached: the note is returned to the reviewer before work starts.
- Too many people in the room and no decision: one approver per stage, named in the brief.
- Reviews too rare: problems found late cost a whole stage; hold them at a fixed rhythm.

## Hand-off

Approved versions, with hashes, to the next stage; notes to the stage that made each noted version; the final
approval to delivery (`render-studio-grade-deliver`).
