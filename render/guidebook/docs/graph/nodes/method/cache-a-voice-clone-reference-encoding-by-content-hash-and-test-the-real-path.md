# Cache a voice-clone reference encoding by content hash and test the real path

Method · `method:cache-a-voice-clone-reference-encoding-by-content-hash-and-test-the-real-path`

Key the expensive speaker-prompt encoding on a hash of the reference audio bytes plus its transcript, store it in memory and on disk, write it atomically, and prove with a call-counting stub that the default generate route uses the cache.

- Source: https://github.com/debpalash/voicestudio/blob/99d8bd7ec8aa5ffefddad6a49c0649232b18641a/backend/engines/cosyvoice_gguf/prompt_cache.py
- First published 2026-04-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/debpalash/VoiceStudio)
- Also called: content-addressed cache, speaker embedding cache, voice clone prompt cache, wiring test

## When to use

Every voice-cloned generation re-encodes the same reference clip, making repeat generations slow.

## Decide

Cache the encoder output, not the final audio; key on content (or path, mtime and text) so an edited clip invalidates it; test wiring on the user-facing route, not only the cache in isolation.

## Inputs

Reference audio file, its transcript, the encoder command or model.

## Method

Hash the audio bytes, a separator and the transcript. Look for a non-empty cached file under that key; on a miss run the encoder into a temp file in the same folder and rename it into place only when the run succeeded and the file is non-empty. Keep a bounded in-memory layer above the disk layer with the same key. In tests, stub the model so it counts encode calls, then drive the real generate entry point twice and assert one encode; simulate a restart by clearing memory and assert the second lookup reads disk.

## Expected artifact

Content-addressed encoder outputs plus a test that fails if any route bypasses the cache.

## Check

Two generations with one voice call the encoder once; changing the transcript or the audio causes a new encode; a failed encode leaves no file.

## Failure clue

Cache tests green while the default engine's native path never calls the cache; a half-written cache file reused after a crash.

## Provenance

debpalash/VoiceStudio backend/engines/cosyvoice_gguf/prompt_cache.py, tests/test_clone_prompt_{cache,wiring}.py, tests/test_prompt_disk_cache.py @99d8bd7e

## Links

- part of [VoiceStudio](../repo/debpalash--voicestudio.md) (`repo:debpalash/voicestudio`): method:cache-a-voice-clone-reference-encoding-by-content-hash-and-test-the-real-path provenance names 'debpalash voicestudio'
