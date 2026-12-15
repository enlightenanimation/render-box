# Run GPU work on a rented Colab kernel from the CLI

Method · `method:run-gpu-work-on-a-rented-colab-kernel-from-the-cli`

Treat a Colab session as a billable live Jupyter kernel: create it with the needed accelerator, run Python or shell calls that share kernel state, sync files, export history as a notebook, and stop it to release the VM.

- Source: https://github.com/googlecolab/google-colab-cli/blob/c30761d67321e82a1d3024c9e83fcfa6944029f5/docs/01_session_management.md
- First published 2026-04-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/googlecolab/google-colab-cli)
- Also called: colab cli, colab operator, remote gpu notebook, rented gpu session
- 'colab cli' also names, in rank order: `repo:googlecolab/google-colab-cli`, `tool:google-colab-cli`

## When to use

A task needs a GPU or TPU briefly and a notebook record of the work.

## Decide

CPU vs GPU vs TPU by need; reuse a running session (state persists) instead of starting new ones; stop when done.

## Inputs

Colab account auth (OAuth or ADC), code, data files.

## Method

Install the CLI; create a session; exec code or open a REPL (same kernel each call); push and pull files; mount Drive if needed; export the session as .ipynb; stop the session.

## Expected artifact

Results files and an exported notebook.

## Check

Session list shows nothing left running; outputs synced locally.

## Failure clue

Forgotten sessions billing; assuming each exec starts fresh.

## Provenance

googlecolab/google-colab-cli@c30761d6 skills/colab-operator/SKILL.md

## Links

- part of [google-colab-cli](../repo/googlecolab--google-colab-cli.md) (`repo:googlecolab/google-colab-cli`): method:run-gpu-work-on-a-rented-colab-kernel-from-the-cli provenance names 'googlecolab google colab cli'
- uses [Google Colab CLI](../tool/google-colab-cli.md) (`tool:google-colab-cli`): method:run-gpu-work-on-a-rented-colab-kernel-from-the-cli provenance names 'google colab cli'
