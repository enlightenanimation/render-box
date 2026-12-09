# Match a synthetic voice to the filmed room

Method · `method:make-synthetic-voice-sound-recorded-in-the-room`

For casual UGC video, make generated speech sound captured on location rather than studio clean.

- Source: post:2012132833200873871
- Also called: de-polish tts, room tone voice, ugc audio realism

## When to use

A generated selfie or bedroom-style video carries TTS that sounds like a podcast.

## Decide

Degrade toward the picture's space instead of polishing: casual cadence, room reverb, device mic colour.

## Inputs

Generated clip, voice take, a description or impulse of the room.

## Method

Write the line with hesitations and uneven pace; synthesise with a conversational voice; add short room reverb and a phone-mic band limit; lay a low room tone bed; skip compression and de-essing that read as studio.

## Expected artifact

A dialogue track whose space matches the visible room.

## Check

Blind A/B listeners pick which take was recorded in the shown room; measure reverb tail and bandwidth against a real phone recording.

## Failure clue

Bone-dry, full-band, perfectly even delivery over a small room picture.

## Provenance

x.com post 2012132833200873871 (@georgesttock)

## Links

- uses [audio.speak](../op/audio.speak.md) (`op:audio.speak`)
- uses [mix.build](../op/mix.build.md) (`op:mix.build`)
