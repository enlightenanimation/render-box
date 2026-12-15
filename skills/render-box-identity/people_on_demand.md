# New speech in a person's own voice, and a still that speaks

Both operations run only for a person's own face and voice, and both read a consent record before any model loads. Write the record as a small `.json` file and send it as `consent`:

```json
{"schema": "render.consent.v1", "project": "spring film", "document": "signed release, folder 12",
 "disclosure": true, "voice_owner": true, "script_rights": true, "non_deceptive": true,
 "inputs": {"voice": "<sha256 of the sample>", "text": "<sha256 of the text file>"}}
```

Every role must be exactly `true`, and `inputs` must hold the hash of the exact files in the call, so a record made for one sample is refused for another (`CONSENT_MISMATCH`). The engine keeps only the record's hash.

- `audio.voice_clone` speaks 1 to 600 characters of English from a 5.5 to 30 s sample of the voice. Roles: `voice_owner`, `script_rights`, `non_deceptive`. Every take carries the model's inaudible watermark; the call reads it back and delivers nothing without it. Keep the mark and label the published piece. Then measure: `audio.speaker_match` with the take as `subject` and the sample as `reference` (0.25 or above on every window), and `audio.line_check` for the words.
- `video.portrait_speak` makes a still or painted face speak a recorded line of 0.5 to 120 s. Roles: `face_rights` (the person pictured agrees, or the picture is an artwork of no living person), `voice_rights`, `non_deceptive`; `inputs` name `source` and `audio`. The file carries a comment tag, not a watermark. Then measure: `face.readback` for the mouth against the sound, `video.face_match` for the face against the still.

Both pull their weights the first time a machine needs them and answer `WEIGHTS_NOT_MIRRORED:<set>` until the set is mirrored. Neither has run on a real machine yet: listen and look before you use a result. To keep a recorded performance's timing and change only its voice, use `audio.voice_convert`; with a filmed performance to copy onto a still, use `video.portrait_animate`.

## The consent record every people operation takes

Every operation that puts a person's face or voice onto new content, or changes what a person says or how their face
looks, also takes the engine's own record as its required `consent` input: `video.face_replace`, `video.face_swap`,
`video.lip_sync`, `video.lip_sync.sharp`, `video.portrait_animate`, `video.portrait_speak`, `audio.voice_convert` and
`audio.voice_clone`. It is a small `render.consent.v1` .json file: `project`, `document` (where the signed permission
is kept), `disclosure` and the operation's roles, each exactly `true`, and `inputs`, the sha256 of that call's own
files, so a record made for one face, shot or voice cannot be used for another. Each operation's row names its roles
and files. A call without it is refused before any machine; a record that grants less, or was made for other files,
is refused `CONSENT_REQUIRED` or `CONSENT_MISMATCH` before any weight is pulled or any model loads. The two helpers
below make and send it from your checked local record. `video.hand_repair` and `face.from_audio` take no record: they
change nobody's identity, face or words.
