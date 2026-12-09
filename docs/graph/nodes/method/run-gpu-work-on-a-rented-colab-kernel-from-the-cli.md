# Run GPU work on a rented Colab kernel from the CLI

Method · `method:run-gpu-work-on-a-rented-colab-kernel-from-the-cli`

Treat a Colab session as a billable live Jupyter kernel: create it with the needed accelerator, run Python or shell calls that share kernel state, sync files, export history as a notebook, and stop it to release the VM.

- Also called: colab cli, colab operator, remote gpu notebook, rented gpu session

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

- part of [google-colab-cli](../repo/googlecolab--google-colab-cli.md) (`repo:googlecolab/google-colab-cli`)
- requires [Google Colab CLI](../tool/google-colab-cli.md) (`tool:google-colab-cli`)
