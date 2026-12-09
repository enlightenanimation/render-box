# Prompt small models with examples and code-enforced format

Method · `method:prompt-small-models-with-examples-and-code-enforced-format`

For sub-2B models, keep one task per prompt, at most about five positive constraints, input-output examples as the spec, no chain of thought, and enforce format with scaffolds and post-processing instead of rules.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/.omp/skills/system-prompts/small-models.md
- Also called: small LLM prompts, tiny model prompting

## When to use

A shared prompt will also be run by a tiny local model (titles, labels, classifiers).

## Decide

Write for the smallest consumer; move every constraint you can into code.

## Inputs

The task, a few correct input-output pairs, the output parser.

## Method

State task, then format, then style; phrase every rule positively with executable vocabulary; give only correct examples (no 'bad' samples, they get copied); prefill or constrain the output shape; strip banned content after generation.

## Expected artifact

Short prompts that tiny models follow reliably.

## Check

Run the prompt on the smallest target model over a fixed input set and count format violations.

## Failure clue

Negated rules ('never include quotes') produce the banned thing; long rule lists displace each other.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/.omp/skills/system-prompts/small-models.md

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`)

## Linked from

- [Write system prompts with literal tags and RFC 2119 keywords](write-system-prompts-with-literal-tags-and-rfc-2119-keywords.md) (`method:write-system-prompts-with-literal-tags-and-rfc-2119-keywords`) alternative to this
