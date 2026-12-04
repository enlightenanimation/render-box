# Science explainer (45 s–5 min)

One idea, understood by seeing it happen. Written as a two-column A/V table. Template:
`templates/science-explainer.av.md`.

## Sidecar numbers

| Field | Value |
| --- | --- |
| `format` | `av` |
| `runtime_s` | from the brief |
| `words_per_second` | 2.3 (about 140 words a minute; sources give 125–160, slower for technical material) |
| `spoken_share_max` | 0.70: a 60 s explainer holds at most 96 narrated words |
| `hook_deadline_s` | 5 |
| `max_line_words` | 20 |
| Rows | one per shot; average shot 3–5 s |

`hook_deadline_s` is when the hook beat has ended and its question is posed. The premise gate checks the
premise's `hook_lands_s` against this same number; a premise beat that runs past it is split in the sidecar.

The 96-word cap is tighter than the 140–150 words a minute that vendor guides allow for a 60 s explainer. That is on
purpose: picture and sound must carry at least 30% of the time alone.

## Structure

| Part | Share | What happens |
| --- | --- | --- |
| Question | 0–10% | A thing happening that the viewer cannot explain, shown, not asked aloud. |
| Wrong model | 10–25% | The common explanation, shown working as a physical model. |
| Test | 25–45% | Something the wrong model predicts, tried in shot; it fails. |
| Right model | 45–70% | The better explanation, built from objects; it passes the same test. |
| Example | 70–85% | One everyday case the right model explains. |
| Consequence | 85–100% | What would change in the world if it were otherwise; end on an image. |

## Rules

- **Diagrams are objects in lit space.** Molecules are marbles, magnets or beads on a real table; a force is a spring
  or a weight; a graph is water levels in glasses or a stack of coins. Each has a lens, a key light and three depth
  layers on its shot card. No Manim or slide look, no flat vector panels, no axis labels, no arrows drawn on the frame.
- **Narration never describes what the picture shows.** It gives what the picture cannot: the cause, the number, the
  name of the thing. If you can delete a sentence and the shot still makes sense, delete it.
- **Write narration first, then cut it to picture.** Draft the full explanation, write the picture column to show it,
  then remove every narration sentence the picture now carries.
- **One idea.** If the Right model needs two mechanisms, make two films.
- **Numbers are said, not printed.** A value appears only as a reading on a real instrument in shot (a thermometer,
  a scale), declared in `text_in_frame`.
- **The wrong model is respectful.** Show why it is believable before it fails.

## Fails

- "Have you ever wondered...?" as the first line.
- A narrator reading the diagram aloud; a labelled diagram; a bullet list of facts.
- A test that the viewer cannot see fail.
- Over 96 words a minute of narration.

## Verify

- `script.spoken_share` at 0.70 and `script.hook` at 5 s.
- `script.parts`: each of the six parts is a sidecar beat with `part` set to `question`, `wrong_model`, `test`,
  `right_model`, `example` or `consequence`, once each and in that order.
- The `carrier` voters see each NARR entry beside its picture cell.
