# Stage 1, `breakdown`: which shots, by what method, under what name

**For.** Decide which shots need an effect, how each will be done, and give each a name every later file carries.
**Takes.** The script or the cut, and the person's brief. **Hands to** `capture` (for a shoot still to come) or
`turnover-<shot>`.

**Make** `shots.json`, one row a shot:

| Field | What |
|---|---|
| `name` | `<show>_<seq>_<shot>`; files add `_<task>_v<nnn>` (task `prep`, `comp`, `track` ...). |
| `method` | one of `cg-object`, `elements-2d`, `removal`, `set-extension`, `sky`, `creature`, `stylised` (the sub-kinds of `render-box-vfx-shot-on-footage`). |
| `frames` | first and last frame of the cut, plus `handles` each side; numbering starts at 1001 when the plate is a frame sequence. |
| `camera` | `locked`, `pan` (turns, no travel) or `travels`: it decides whether a solve is possible. |
| `crosses` | what passes in front of the effect area (it decides the mattes). |
| `needs` | which optional stages run: `previs`, `assets-anim`. |

**Operations.** `media.probe` for each source clip's facts; `media.evidence` to read the cut's frames, cuts and
sound when only an edit is given; `measure.cuts` to confirm the shot boundaries against the edit's cut list.
`video.frames` with `sheet` for one contact sheet a shot.

**Check.** Every shot has exactly one name, one method and one frame range inside its clip; the cut list from
`measure.cuts` agrees with the ranges within `tolerance_frames` 1. A shot the camera rules out (method `cg-object`
on a `pan` with no travel) is changed to a 2D method here, not discovered at matchmove.

**The world holds** `shots.json`, the contact sheets as evidence outside the world, the brief.

**Usual failures.** Names invented later per department, so files stop matching; a removal planned on close
parallax with moving leaves (it fails; say so now); handles forgotten, so a later trim has no frames.

**Hosted:** waits for the frontier-first decision.

**Ask the index.** "How do I find hard cuts in an edit and compare them to a cut list?" "Can a nodal pan be
camera-solved?"

**Sources.** Studio: Toronto film office roles (supervisor and producer decide method and cost); Netflix shot and
version naming. Practice: an open Nuke pipeline that names `{show}_{seq}_{shot}_{task}` with a version per
script; an open ingest tool that warns its numbering starts at 0001, not 1001. See [../SOURCES.md](../SOURCES.md).
