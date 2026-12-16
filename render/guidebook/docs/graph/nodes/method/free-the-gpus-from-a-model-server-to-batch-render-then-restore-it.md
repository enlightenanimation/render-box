# Free the GPUs from a model server to batch-render, then restore it

Method · `method:free-the-gpus-from-a-model-server-to-batch-render-then-restore-it`

When a local model server holds the GPUs, queue render jobs as JSON, stop the server, wait for memory to drop, split frame ranges across cards, render, then bring the server back.

- Source: https://github.com/boxwrench/qwen4-35b-a3b-wrench/blob/62dcedf0194cb81279831c5d74bb7e1b974c61f4/ember/prompt-render-queue.md
- First published 2026-12-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/boxwrench/qwen4-35b-a3b-wrench)
- Also called: deferred final render, gpu sharing llm and renderer, render queue
- 'render queue' also names, in rank order: `method:drive-a-live-blender-over-a-local-bridge-and-render-headless`

## When to use

Model runs and final renders compete for the same GPUs and CPU renders dominate wall time.

## Decide

Let the model ship a scene plus a render spec; render finals later in a batch on freed GPUs.

## Inputs

job files (blend, frames, fps, size, engine, samples, device, optional audio and camera script), the server compose file

## Method

Default to a dry run that prints the plan. With go: refuse while an agent run is active, stop the server, wait (bounded) until each card shows under about 2 GiB used, split each job's frame range in two and render halves in parallel, one process per card, mux audio to MP4, then restart the server and confirm it answers. First run a device test matrix (CPU baseline, HIP, Vulkan EEVEE) with per-case timeouts and record seconds per frame and errors.

## Expected artifact

MP4s per job and a speed table per device

## Check

server is back up and answering; every queued job produced its frames and MP4

## Failure clue

GPU path crashing mid-queue; server never restarted after a failed job

## Provenance

boxwrench/qwen4-35b-a3b-wrench@62dcedf019 ember/prompt-render-queue.md

## Links

- part of [qwen4-35b-a3b-wrench](../repo/boxwrench--qwen4-35b-a3b-wrench.md) (`repo:boxwrench/qwen4-35b-a3b-wrench`): method:free-the-gpus-from-a-model-server-to-batch-render-then-restore-it provenance names 'boxwrench qwen4 35b a3b wrench'
- uses [blender](../tool/blender.md) (`tool:blender`): read in boxwrench/qwen4-35b-a3b-wrench at 62dcedf0194c: ember/prompt-render-queue.md names 'blender'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in boxwrench/qwen4-35b-a3b-wrench at 62dcedf0194c: ember/prompt-render-queue.md names 'ffmpeg'
