# LoRA fine-tune TRELLIS.2 geometry on your own meshes

Method · `method:lora-finetune-trellis2-geometry-on-your-own-meshes`

Adapt the sparse-structure and shape flows of TRELLIS.2 to a mesh collection with LoRA on rented GPU jobs, keeping data, checkpoints and metrics on the Hub, then generate meshes from images with the adapters.

- Source: https://github.com/suvadityamuk/trellis2-finetuning/blob/9f9a4bcf1480f5d1dab85045a3dd10df50a1ccdc/AGENTS.md
- First published 2026-11-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/suvadityamuk/trellis2-finetuning)
- Also called: TRELLIS.2 LoRA, custom 3D style, image to 3D fine-tune

## When to use

Base image-to-3D outputs miss a house style or object class you own meshes for.

## Decide

Fine-tune geometry flows only; confirm GPU cost and dry-run before training.

## Inputs

A set of meshes, rendered conditioning images, a Hub account, a GPU job runner.

## Method

Preprocess meshes into the model's sparse structure and shape latents with the prep image, dry-run, train LoRA adapters with the train image while logging metrics, then run generation with the adapters on test images and compare with base outputs.

## Expected artifact

LoRA adapter weights and generated meshes.

## Check

Held-out image generations versus base; training loss and metrics dashboards.

## Failure clue

Overfit adapters that copy training meshes; jobs run without a cost check.

## Provenance

suvadityamuk/trellis2-finetuning skills/trellis2-lora/SKILL.md

## Links

- part of [trellis2-finetuning](../repo/suvadityamuk--trellis2-finetuning.md) (`repo:suvadityamuk/trellis2-finetuning`): method:lora-finetune-trellis2-geometry-on-your-own-meshes provenance names 'suvadityamuk trellis2 finetuning'
- uses [TRELLIS.2](../model/microsoft--trellis.2.md) (`model:microsoft/trellis.2`): method:lora-finetune-trellis2-geometry-on-your-own-meshes summary names 'trellis 2'
