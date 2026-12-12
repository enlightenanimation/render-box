# Optional English text-to-voice cloning with Chatterbox Nano

[voice_nano.py](voice_nano.py) is an optional local Python adapter for one cleared line of English dialogue
and one approved reference recording. It runs independently of Render Box workers. It has no hosted operation
or MCP tool ID. Its model runtime and output quality still need measurement on the intended machine.

Read the [identity and consent rules](SKILL.md) first. Use a documented, approved character voice.
The speaker must authorize this exact line, project, synthetic use and disclosure. Do not portray a real person
as having said something they did not, impersonate a speaker or bypass a verification check.

## License and support

The [Nano model card](https://huggingface.co/ResembleAI/chatterbox-nano) lists MIT. The
[Chatterbox code](https://github.com/resemble-ai/chatterbox/blob/ab55923c27757c90cfcc407baa57dc25a7d25217/LICENSE)
and [Perth](https://github.com/resemble-ai/Perth/blob/ff1c8ac55a976971245cdd53c18d6131ca00d993/LICENSE)
also use MIT. Preserve the copyright and license notices with redistributed copies. Review third-party
dependencies separately. These licenses give no rights to someone's voice, recording or script.
[Chatterbox is archived](https://github.com/resemble-ai/chatterbox/blob/ab55923c27757c90cfcc407baa57dc25a7d25217/README.md).
The publisher no longer provides maintenance.

## Prepare the local files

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

On a connected preparation machine, start in a trusted checkout. These commands target Linux x86-64 with
[CPU PyTorch](https://docs.pytorch.org/get-started/previous-versions/), Git and a current pip. Install
Perth separately and give only Chatterbox `--no-deps` to avoid its
[moving Perth dependency](https://github.com/resemble-ai/chatterbox/blob/ab55923c27757c90cfcc407baa57dc25a7d25217/pyproject.toml).
No voice, script, consent record or API key is needed for setup.

```sh
python3.11 -m venv .nano-env
. .nano-env/bin/activate
python -m pip install torch==2.6.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install 'numpy>=1.24,<2' librosa==0.11.0 s3tokenizer==0.3.0 transformers==5.2.0 \
  diffusers==0.29.0 conformer==0.3.2 safetensors==0.5.3 spacy-pkuseg pykakasi==2.3.0 \
  gradio==6.8.0 pyloudnorm omegaconf \
  'resemble-perth @ git+https://github.com/resemble-ai/Perth.git@ff1c8ac55a976971245cdd53c18d6131ca00d993'
python -m pip install --no-deps \
  'chatterbox-tts @ git+https://github.com/resemble-ai/chatterbox.git@ab55923c27757c90cfcc407baa57dc25a7d25217'
python -m pip check
hf download ResembleAI/chatterbox-nano \
  t3_nano_v1.safetensors s3gen_meanflow.safetensors ve.safetensors added_tokens.json \
  merges.txt special_tokens_map.json tokenizer_config.json vocab.json \
  --revision 71ccd1d0081b430592cea481f4307e764e07bc64 --local-dir models/nano
```

Keep a private dependency lock for the resolved environment. The commands pin the loaders and key libraries,
but do not lock every transitive dependency. Use regular files in `models/nano`. The Hub's optional
`.cache` metadata directory can stay. Make the model directory read-only. Disconnect before adding private inputs.

## Offline check

In that environment, check file hashes, framework versions, package imports and the local text tokenizer
without constructing speech or watermark models.

```sh
python skills/render-box-identity/voice_nano.py --check-bundle --model-dir models/nano
```

Look for `tokenizer_size` 50276, `bundle_bytes` 1979360257 and `inference_checked` false.
If this fails, check the pinned sources and local packages. This recipe has been checked against upstream
metadata and simulated dependencies. A clean installation and authorized generation still need verification
on the selected machine.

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
watermarking, PCM conversion and watermark detection. A median above 300 seconds returns exit 2. This is an observation for that
line and hardware. It does not impose a timeout or establish performance on a hosted worker.
To make one take without measuring, omit `--measure` from both commands.

The [Perth detector](https://github.com/resemble-ai/Perth/blob/ff1c8ac55a976971245cdd53c18d6131ca00d993/src/perth/perth_net/perth_net_implicit/perth_watermarker.py)
must return a positive result on the final quantized samples before the adapter writes audio. Detection can
make mistakes and cannot establish identity or consent. Listen to the entire result against the authorized
words. Review timing, identity, pronunciation and meaning.
Keep the upstream watermark and label the voice as synthetic wherever the audio is used.
