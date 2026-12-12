# Optional English text-to-voice cloning with Chatterbox Nano

[voice_nano.py](voice_nano.py) is an optional local Python adapter for one cleared line of English dialogue
and one approved reference recording. It runs independently of Render Box workers. It has no hosted operation
or MCP tool ID. Its model runtime and output quality still need measurement on the intended machine.

Read the [identity and consent rules](SKILL.md) first. Use a documented, approved character voice.
The speaker must authorize this exact line, project, synthetic use and disclosure. Do not portray a real person
as having said something they did not, impersonate a speaker or bypass a verification check.

## Offline preparation

Use a trusted, isolated Python 3.11 environment with CPU PyTorch, the upstream dependencies and these revisions.

- [Chatterbox source](https://github.com/resemble-ai/chatterbox/tree/ab55923c27757c90cfcc407baa57dc25a7d25217)
  provides the Nano-capable `ChatterboxTurboTTS.from_local` loader.
- [Perth](https://github.com/resemble-ai/Perth/tree/ff1c8ac55a976971245cdd53c18d6131ca00d993)
  supplies the implicit audio watermark. Keep the packaged checkpoint, `hparams.yaml` and `id.txt` together.
  Pin this revision explicitly when preparing dependencies. The Chatterbox project metadata otherwise points
  to a moving branch.
- [Nano model files](https://huggingface.co/ResembleAI/chatterbox-nano/tree/71ccd1d0081b430592cea481f4307e764e07bc64)
  belong in a dedicated read-only folder. Include only `t3_nano_v1.safetensors`, `s3gen_meanflow.safetensors`,
  `ve.safetensors`, `added_tokens.json`, `merges.txt`, `special_tokens_map.json`, `tokenizer_config.json`
  and `vocab.json`. The full repository contains an extra decoder and optional default voice conditionals.
  The adapter refuses those extra files.

The three Nano tensors and Perth checkpoint total 1,977,899,708 bytes. With tokenizer and watermark
configuration the selected bundle is 1,979,360,257 bytes. Python packages, working memory and scratch space
are separate. The adapter verifies the three tensors by SHA-256 and checks the remaining files and inference
loader against the pinned Git blob IDs before loading. It disables Hub downloads and implicit credentials.
Keep the environment offline. No model files ship with this helper.

## Consent, generation and measurement

Prepare `line.txt` with one line of up to 300 characters and `prompt.wav` with 6 to 15 seconds of a single
clean voice in mono 16-bit PCM. The following dry run prints a local consent template and loads no model.

```sh
python3 skills/render-box-identity/voice_nano.py --project P1 --target prompt.wav --script line.txt \
  --measure > nano-rights.json
```

In the local template, use `document` to reference the actual authorization. Confirm the speaker's permission,
script rights, everyone else affected, the non-deceptive purpose and the disclosure plan before marking
`voice_owner`, `script_rights`, `others`, `non_deceptive` and `disclosure` true. Preserve the input hashes,
project and workflow settings. Revisit the record whenever these change. The record documents your attestation.

```sh
python3 skills/render-box-identity/voice_nano.py --project P1 --target prompt.wav --script line.txt \
  --measure --consent nano-rights.json --model-dir models/nano --out out/nano-review --execute
```

With `--measure`, this runs one cold generation and three warm repetitions on CPU with the same prompt,
line and seed. It keeps the final `altered.wav` and a private `review.json`. The latter separates setup and
first generation from the warm times and median. The measured interval includes prompt processing, synthesis,
watermarking and PCM conversion. A median above 300 seconds returns exit 2. This is an observation for that
line and hardware. It does not impose a timeout or establish performance on a hosted worker.
To make one take without measuring, omit `--measure` from both commands.

Listen to the entire result against the authorized words. Review timing, identity, pronunciation and meaning.
Keep the upstream watermark and label the voice as synthetic wherever the audio is used.
