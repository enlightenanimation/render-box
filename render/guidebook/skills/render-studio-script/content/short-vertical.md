# Short vertical (9:16, 15–60 s)

One idea, shown fast, that works with the sound off and no text. Template: `templates/short-vertical.fountain`.

## Sidecar numbers

| Field | Value |
| --- | --- |
| `format` | `fountain` |
| `runtime_s` | 15, 20, 30, 45 or 60 (from the brief) |
| `words_per_second` | 2.5 |
| `spoken_share_max` | 0.40 (0.30 when it is a story) |
| `hook_deadline_s` | 3 |
| `max_line_words` | 12 |
| Shots | one per 2–3 s: 6–8 for 20 s, 10–15 for 30 s, 20–30 for 60 s |

`hook_deadline_s` is when the hook beat has ended and its question is posed. The premise gate checks the
premise's `hook_lands_s` against this same number; a premise beat that runs past it is split in the sidecar.

These are planning values: no primary source gives short-form shot counts. Calibrate them on your first 20 films.

## Structure

| Part | Time (30 s film) | What happens |
| --- | --- | --- |
| Hook | 0–3 s | A concrete image already in motion that asks one question. No set-up shot, no logo. |
| Build | 3–20 s | The one idea develops in 4–8 shots; each shot changes one thing. |
| Payoff | 20–27 s | The answer to the hook's question, as an image. |
| Loop or CTA | 27–30 s | The last frame matches the first frame's composition so the replay is seamless, or one spoken CTA. |

## Rules

- **The hook is a picture and a sound, never a caption.** Most views start muted, so the first 3 s must read with the
  sound off; the sound then rewards those who turn it on.
- **The hook must cause the payoff.** A shock unrelated to the idea is a bait cut; viewers leave at the switch.
- **One idea.** If the beat sheet needs "and then" twice, it is two shorts.
- **Safe zones (1080×1920).** Keep faces and the key action inside x 100–950 px and y 260–1500 px; platform buttons
  and descriptions cover the rest. Planning values only: check the target platform's current guide.
- **Close and readable.** Medium close-ups and close-ups; a wide shot only when the space is the point. A subject
  must fill at least a third of the frame height.
- **Loop ending.** Write the last beat's `ending.image` as the same framing as beat 1, and say so in the sidecar.
- **Captions** for accessibility go in a delivered `.srt`, never in the frame or the script's action lines.

## Fails

- A hook that is a statement ("Here's why...") rather than an image.
- Three ideas in 30 s; a set-up shot before the hook.
- Text doing the work: "POV:", a caption hook, a countdown overlay.
- Dialogue lines over 12 words, which force a held shot.

## Verify

- `script.hook` with `hook_deadline_s: 3`; `script.spoken_share` at 0.40.
- Count the beats: shots planned ÷ runtime between 1/3 and 1/2 per second.
- A silent-pass check later (animatic stage): a model shown keyframes only must state the hook's question.
