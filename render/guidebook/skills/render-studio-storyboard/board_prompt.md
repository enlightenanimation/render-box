# Board prompt skeleton (one frame per call)

References, in this order, each named once with its role (at most 4 character references a call; check the service's
current limits):

- Image A is `<character>` (`look/characters/<char>/front.png`, state `<state>` from `boards/continuity.json`).
- Image B is `<character 2>`, when present.
- Image C is the place (`look/locations/<loc>/<wide|reverse_a|reverse_b>.png`, the plate nearest this angle).
- Image D is the look (the preset's hero plate).
- Image E is the previous board, only when this shot continues the same location.

Prompt, as plain sentences, from the shot card and the locked preset:

1. The preset's output spec and technical route, word for word.
2. Camera: `<size>`, `<angle>`, `<lens>`mm, `<mount>`; the frame at the move's key moment (for a push in, its end).
3. `<character from image A>` `<action, as the one moment this board shows>`, facing `<screen direction>`, eyes
   `<eyeline>`.
4. Place: `<the place from image C>`, `<time of day and weather>`; props in their state from the continuity table.
5. Light: key from `<motivated_by>`, `<kelvin>` K, from `<side>`; fill `<ratio>`; practicals.
6. Depth: foreground `<fg>`; middle `<mg>`; background `<bg>`.
7. The preset's signature features, word for word; the scene's palette tokens as colour words.
8. "One continuous painted frame, edge to edge."

Fix request (annotate-then-regenerate), with the marked copy as the only image besides the references:
"Make each change the magenta marks ask for. Then remove every magenta mark and every written note. Keep everything
else as it is." Then run `board_measure.py leak` on the result.

Never: the words the not-slide lint bans, quoted words that are not a listed prop, shot codes or numbers, "storyboard",
"sketch sheet", "panels", or a brand or artist to imitate. Lint with the kit's `not-slide` (`lint.prompt`) before the call.
