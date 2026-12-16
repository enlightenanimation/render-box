# One person in many shots: save the identity pack once

When a person appears in more than one shot, save their approved pack once in the project world, not in a
document. Each producer agent rebuilding the slot list by hand drifts: it leaves references out and the
likeness shifts.

1. Save the pack with `world_change`: the approved reference files under `packs/<name>/` and one manifest,
   `packs/<name>/pack.json`, with `schema` `render.identity_pack.v1`, `name` (the folder's), `identity` (the
   approved identity paragraph), `references` (`[{slot, path, sha256}]`, one per approved image or clip),
   `required` (the slots every shot of this person carries), `face_match` (`{op, min_similarity}`, the pass
   line, for example `video.face_match` at the approved similarity), `sets` (the approved set names) and
   `voice` (`{path, sha256, tag, source, consent}`): tag the voice reference `raw` for a real recording of the
   person or `generated` for model speech, name its source, and point `consent` at the record it rests on.
2. Name the pack in every shot of that person. Send all of its required references and its identity paragraph,
   and take the shot's set from `sets`.
3. Before generating, run `world_pack_check` with the world, the pack name and the shot's references as
   `inputs: [{slot, sha256}]`. It answers which slots are filled and which are empty. `PACK_SLOT_EMPTY` means a
   required reference is missing from the shot. `PACK_FILE_CHANGED` means a reference is not the approved file.
   Fix the shot and do not generate until the check passes. For a shot where the person speaks, send
   `voiced: true`. `PACK_VOICE_NOT_RECORDED` means the pack has no real recording of their voice: get one
   recorded with consent. Do not clone a voice from generated speech.
4. After generating, run the pack's `face_match` op on the result against its references. Keep the shot only
   at or above `min_similarity`. A pass shows likeness, not consent: the consent record still applies.
