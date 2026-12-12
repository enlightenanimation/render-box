# Documentary (60 s–10 min)

Real places and people, shown; narration written to the picture, not over it. Written as a two-column A/V table.
Template: `templates/documentary.av.md`.

## Sidecar numbers

| Field | Value |
| --- | --- |
| `format` | `av` |
| `runtime_s` | from the brief |
| `words_per_second` | 2.3 (140 words a minute) for narration; interview bites are timed from the recording |
| `spoken_share_max` | 0.60 |
| `hook_deadline_s` | 10% of the runtime, at least 6 s |
| `max_line_words` | 25 |
| Rows | one row per shot; a page of A/V table is about one minute |

`hook_deadline_s` is when the hook beat has ended and its question is posed. The premise gate checks the
premise's `hook_lands_s` against this same number; a premise beat that runs past it is split in the sidecar.

## Audio labels (the audio column)

| Label | Meaning |
| --- | --- |
| `NARR:` | Scripted narration, recorded later |
| `SOT (NAME):` | Sound on tape: a person speaking in a recorded interview or scene. Quote the bite word for word; put its source take and in/out times in the row's `notes` cell |
| `AMB:` | The place's own sound, recorded or built (room tone, wind, machines) |
| `SFX:` | A single synced sound |
| `MUSIC:` | Score, with its entry and exit described by what happens in picture |
| `SILENCE:` | Room tone only; never digital silence |

## Structure

| Part | Share of runtime | What happens |
| --- | --- | --- |
| Open | 0–10% | The place or the person at work, with its own sound; no narration for the first 3 s. |
| Question | by 15% | What this film wants to know, raised by what we see or by the subject's own words. |
| Body | 15–85% | Scenes, each with one thing learned; interview bites covered by B-roll after their first 2 s. |
| Return | last 15% | Back to the opening place, changed by what we now know. |

## Rules

- **Narration is written to picture.** Write the picture column first, then add narration only where the picture
  cannot carry a fact (a date, a number, a cause). Never describe what is in the frame.
- **Let people speak.** Prefer an SOT bite to narration that paraphrases it. A bite is at most 20 s before cover.
- **Cover every bite.** After the speaker is seen for 2 s, the picture shows what they are talking about; the face
  returns for the emotional line.
- **Name people with the world, not with text.** No lower thirds: introduce a person by a shown name on their own door,
  van or tool (a lit prop in `text_in_frame`), by another person saying it, or by narration.
- **Facts are sourced.** Every narration fact names its source in the row's notes; the `continuity` voters check it.
- **Consent.** Real people appear only with documented consent; generated likenesses of real people are not used.
- **Music enters on picture.** Write where music enters and leaves in terms of the picture ("as the gate opens").

## Fails

- Narration over every second; narration that reads the picture aloud.
- A talking head for more than 20 s without cover; a lower third or a caption naming the speaker.
- An opening drone shot over a town with music and no question.

## Verify

- `script.spoken_share` at 0.60 counts NARR and SOT words; time SOT from the recording when it exists.
- `script.sot_source`: every sidecar line with `kind: "sot"` has `source: {take, in, out}` (HH:MM:SS, out after
  in), matching the row's notes; the checker times the bite as out − in. Confirm in/out fall inside the take with
  `media.probe` on the take itself.
- The `carrier` voters see the picture column alone first and must state the film's question from it.
