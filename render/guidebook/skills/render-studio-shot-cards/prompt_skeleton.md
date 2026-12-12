# Shot prompt skeleton (one frame or one shot per call)

Fill each line from the card, in this order, as plain sentences. Leave out a line the route does not use.

1. Camera: `<size>`, `<angle>`, `<lens>`mm lens, `<mount>`; `<move>` and `<move_detail>` in words (only when no reference video carries it).
2. Subject: who or what, by the name the reference images carry ("the keeper from image A"), in the card's
   `wardrobe` phrase word for word.
3. Action: the card's `action`, then each beat as `from <s0> s to <s1> s, <seen>`.
4. Place: the location from the location plate ("the lamp room from image B"), time of day, weather.
5. Light: key from `<motivated_by>` at `<kelvin>` K from `<side>`; fill at `<kelvin>` K, `<key_to_fill>` to 1 under the key; practicals.
6. Depth: foreground `<fg>`; middle `<mg>`; background `<bg>`.
7. Look: the style preset's signature features and palette words for the scene `<palette_token>` in `look/colour_script.json`.
8. Sound (route B only, when the provider's audio is wanted as a reference): ambience and effects from `sound`.
9. Constraints, as positive facts: "one unbroken shot", "the camera stays on its tripod", "the only light is the lamp".

Never write: the words the not-slide lint bans (slide, card, title, label, caption, panel, layout, UI,
infographic, poster, grid), quoted words that are not a listed prop, shot codes, timecodes, or a brand to imitate.
Lint the filled prompt with the kit's `not-slide` (`lint.prompt`) before any paid call.
