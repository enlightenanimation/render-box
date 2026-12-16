# Short drama (one episode, 60–120 s, usually 9:16; also the shape for a narrative short)

A cold open near the conflict, one turn, and a hanging final image. Template: `templates/short-drama.fountain` with its
sidecar `templates/short-drama.json`. The capstone *Out of Tune* uses these rules.

## Sidecar numbers

| Field | Value |
| --- | --- |
| `format` | `fountain` |
| `runtime_s` | 60–120 per episode; 75–90 for a stand-alone short |
| `words_per_second` | 2.5 |
| `spoken_share_max` | 0.30 |
| `hook_deadline_s` | 8 |
| `max_line_words` | 12 |
| `turn_window` | `[0.55, 0.75]` |
| Shots | 14–22 for 75 s: median about 3 s, one hold of 6–8 s at the turn |

`hook_deadline_s` is when the hook beat has ended and its question is posed. The premise gate checks the
premise's `hook_lands_s` against this same number; a premise beat that runs past it is split in the sidecar.

## Structure (90 s)

| Part | Time | What happens |
| --- | --- | --- |
| Cold open | 0–8 s | Enter in the middle of the conflict; the first image asks the episode's question. |
| Development | 8–60 s | 3–4 beats; each line of dialogue moves power from one character to the other. |
| Turn | 55–75% of runtime | One reversal of what the viewer understands. Exactly one. |
| Cliffhanger | last 10–15 s | An image that answers the hook and opens a bigger question. No resolution, no music sting over it. |

## Rules

- **Write the ending first.** Fix the cliffhanger image and its sound before the first line; every beat must lead to it.
  For a series, write every episode's last image before episode 1's draft.
- **Every line shifts power or stakes.** If a line could be swapped to the other character without change, cut it.
- **Short lines.** 12 words at most; most 2–8. Long speeches in 9:16 force a held close-up.
- **Faces and hands.** Close-ups and reactions carry it in 9:16; a reaction shot is a beat when it shows a decision.
- **Props hold the plot.** A key, a folder, a mug: name each in `props_used` so continuity can track who has it.
- **Silence at the turn and the end.** Mark them in `heard` (room tone, not dead air); the score stage cuts music
  0.5–1.5 s before the turn so its return lands.
- **One turn.** Two reversals in 90 s read as noise; none reads as a sketch.

## Fails

- A pilot that spends 20 s on who these people are before anything is at stake.
- Repeated tension: the same argument twice with louder words.
- Over-explaining the cliffhanger with a line ("He's the one who took it!").
- Padding before the end: beats with no `change`.

## Verify

- `script.hook` (8 s), `script.spoken_share` (0.30), `script.beat_change` and `script.ending`.
- The turn: exactly one beat has `"turn": true`; its `t0` lies between 55% and 75% of the runtime and its
  `value_before`/`value_after` have opposite signs (template: b5 at 58 s of 90, −0.7 to 0.4). Read it from the sidecar.
- The `originality` voters check `cliches.md`; the `subtext` voters read the role-play notes' deleted lines.
