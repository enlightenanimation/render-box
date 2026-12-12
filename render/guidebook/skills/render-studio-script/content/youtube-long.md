# Long-form online video (16:9, 8–20 min)

A presenter-led or narrated film that keeps a promise across minutes. Written as an A/V table with a loop map.
Template: `templates/youtube-long.av.md` (the opening 2:30 and the full loop map).

## Sidecar numbers

| Field | Value |
| --- | --- |
| `format` | `av` |
| `runtime_s` | 480–1200 (from the brief) |
| `words_per_second` | 2.5 for a presenter to camera; 2.3 for voice-over on picture |
| `spoken_share_max` | 0.70 (hard ceiling: 30% of the runtime is picture and sound alone) |
| `hook_deadline_s` | 30 |
| `max_line_words` | 25 |
| Shots | average shot 4–6 s on picture sections; a presenter shot may run 10–20 s |

`hook_deadline_s` is when the hook beat has ended and its question is posed. The premise gate checks the
premise's `hook_lands_s` against this same number; a premise beat that runs past it is split in the sidecar.

## Structure

| Part | Time | What happens |
| --- | --- | --- |
| Hook | 0:00–0:30 | Show the end state or the stakes first, then state the promise in one sentence a viewer can repeat. |
| Loop map | inside the hook | Open 2–3 questions (loops) the film will answer; each has a close time in the sidecar. |
| Body | sections of 60–90 s | Each section ends with a re-hook: a new question, a reveal, or a change of place or format. |
| Payoff | last 10% | Close every loop, the promise last. |
| CTA | last 10–20 s | One request, spoken, over picture. |

## Rules

- **Promise early, pay late.** State in the hook exactly what the viewer will see by the end, and show it last.
- **Loops are written down.** Add `"loops"` to the sidecar, each end as a beat id or in seconds as the template's
  loop map gives it: `{"id": "L1", "opened_at": "b1", "closed_by": "b14"}` or `{"id": "L1", "opened_at_s": 8,
  "closed_at_s": 680}`. Every loop closes before the CTA (a beat with `kind: "cta"`); at least one closes in the
  middle third so the promise feels kept.
- **Re-hook every 60–90 s.** Sources disagree (60–90 s versus up to 3 min); use 90 s as the upper limit and mark
  each re-hook beat with `"rehook": true`.
- **The presenter is picture.** A presenter's performance is a carrier (`performance`), but a talking head over 20 s
  with nothing changing is a slide with a face: cut to the object, the hands or the place.
- **Graphics are objects.** A comparison is two things side by side on a bench, a measurement is a real ruler or
  gauge in shot. No charts, panels or lower thirds.
- **No early subscribe request.** It spends the hook on the channel, not the film.

## Fails

- A hook that explains the channel or the sponsor before the promise.
- A loop opened and never closed, or closed with a line instead of a shown result.
- A body section longer than 90 s with no re-hook; three talking-head minutes in a row.

## Verify

- `script.hook` with `hook_deadline_s: 30`; `script.spoken_share` at 0.70.
- `script.loops`: every loop opens before it closes and closes before the CTA; one closes in the middle third.
- `script.rehook`: from 0 s through each `rehook` beat's `t0` to the payoff (last 10%), no gap over 90 s.
- The `type_fit` voters are shown the loop map beside the beat table.
