# Grow an experiment tree with one fixed run command

Method · `method:grow-an-experiment-tree-with-one-fixed-run-command`

Hold variants of code or config as branches from a root baseline; every node runs the same command in the same environment and differs only in committed files.

- Source: https://github.com/rlaope/oh-my-hermes/blob/e81ff2fc33afcd0282de64d82258d94419424f71/.claude/agent-skills/ulw-loop/references/experiment-tree.md
- First published 2026-06-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/rlaope/oh-my-hermes)
- Also called: experiment tree, hyperparameter branches, sweep branches

## When to use

A measured loop comparing many training, eval or render variants.

## Decide

Hyperparameters go into a config file on the node's branch, never onto the command line or an env prefix.

## Inputs

Root baseline code and its run command.

## Method

Branch each attempt from its parent; fix setup errors while the node is provisional; freeze it once a run answers its question; start a new root when the run contract must change.

## Expected artifact

A tree of branches each with a frozen result.

## Check

Every node's diff from its parent is only committed code/config; all ran the same command.

## Failure clue

Results compared across differing commands or environments.

## Provenance

rlaope/oh-my-hermes .claude/agent-skills/ulw-loop/references/experiment-tree.md

## Links

- part of [oh-my-hermes](../repo/rlaope--oh-my-hermes.md) (`repo:rlaope/oh-my-hermes`): method:grow-an-experiment-tree-with-one-fixed-run-command provenance names 'rlaope oh my hermes'
