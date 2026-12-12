# Advertisement (15, 30 or 60 s; a brand-film variant)

One promise, proved on screen. Written as a two-column A/V table. Template: `templates/advertisement.av.md`.

## Sidecar numbers

| Field | 15 s | 30 s | 60 s |
| --- | --- | --- | --- |
| `format` | `av` | `av` | `av` |
| `words_per_second` | 2.5 | 2.5 | 2.5 |
| `spoken_share_max` | 0.60 | 0.60 | 0.60 |
| Word cap (from the share) | 22 | 45 | 90 |
| `hook_deadline_s` | 3 | 3 | 5 |
| `max_line_words` | 12 | 12 | 15 |
| Shots | 4–6 | 8–12 | 15–25 |

`hook_deadline_s` is when the hook beat has ended and its question is posed. The premise gate checks the
premise's `hook_lands_s` against this same number; a premise beat that runs past it is split in the sidecar.

Published guides give 30–50 words for 15 s and 65–100 for 30 s. Those leave no room for picture alone; the caps above
follow the owner rule. Shot counts are planning values.

## Structure (Hook, Problem, Solution, Proof, CTA)

| Part | 15 s | What happens |
| --- | --- | --- |
| Hook | 0–3 s | The problem already happening to someone, in one image and one sound. |
| Problem | 3–5 s | The cost of it, shown on a face or an object. |
| Solution | 5–9 s | The product doing its one job, in hand, in use. |
| Proof | 9–12.5 s | A fact the viewer sees: a measurement on a real instrument, a before and after in one shot, a test. |
| CTA | 12.5–15 s | One spoken line with the product name; the packshot is the one title card, at most 2.5 s. |

**Brand-film variant** (30–60 s): drop Problem and Proof. One human moment (a choice, a gesture between two people),
the product as the answer to it in one image, and the name. Spoken share 0.30.

## Rules

- **One promise.** The script names one benefit; a second benefit is a second advert.
- **Proof is shown, never claimed.** "Lasts all day" is a claim; a dial reading after a cut to evening light is proof.
  Every proof fact is true and sourced in the row's notes.
- **The logo lives on the product.** The packshot shows the product lit, in a real place, with its own printed name
  (a prop in `text_in_frame`). It is the only title card, declared as a beat with `kind: "title"`.
- **No legal text, prices or offers on the frame.** Those go in the delivery notes and the platform's own fields.
- **No brand or franchise to imitate.** Write the product's own world; never "in the style of" another brand's adverts.
- **The CTA is spoken or shown in use,** never a button, banner or URL on the frame.

## Fails

- A hook about the brand rather than the viewer's problem.
- A slow-motion product spin in a void; a stock happy family as the proof.
- Over the word cap; a voice-over in every second.
- A spec list read aloud.

## Verify

- `script.spoken_share` at 0.60 (0.30 brand film); `script.no_text` with the packshot as the only title beat.
- The proof beat names its evidence prop in `props_used`; the `type_fit` voters check that the proof is visible.
- Count rows against the shot range for the length.
