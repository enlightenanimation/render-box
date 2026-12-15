# Fine-tune TTS with GRPO on an ASR error reward

Method · `method:fine-tune-tts-with-grpo-on-an-asr-error-reward`

Improve a speech model by sampling several syntheses per text, transcribing each with an ASR model, rewarding low word error rate, and updating the policy with group-relative advantages.

- Source: https://github.com/funaudiollm/cosyvoice/blob/074ca6dc9e80a2f424f1f74b48bdd7d3fea531cc/examples/grpo/cosyvoice2/README.md
- First published 2024-07-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/QwenAudio/CosyVoice)
- Also called: cosyvoice grpo, tts reinforcement learning wer reward

## When to use

A TTS model mispronounces or skips words and paired data is limited.

## Decide

Use ASR word error rate as the reward; convert checkpoints between the TTS format and the RL trainer format.

## Inputs

Pretrained TTS checkpoint, text dataset, ASR model.

## Method

Prepare text data; convert the model to the trainer format; generate a group of samples per text; score each by transcribing and computing WER; compute group-relative advantages and update; convert back; evaluate WER on a held-out set.

## Expected artifact

Fine-tuned TTS checkpoint and WER report.

## Check

Held-out WER drops versus the base model.

## Failure clue

Reward hacking by short or silent outputs if length is not checked.

## Provenance

funaudiollm/cosyvoice examples/grpo (reward_tts.py, compute_wer.sh, run.sh); read from paths only

## Links

- part of [CosyVoice](../repo/funaudiollm--cosyvoice.md) (`repo:funaudiollm/cosyvoice`): method:fine-tune-tts-with-grpo-on-an-asr-error-reward provenance names 'funaudiollm cosyvoice'
