# Write system prompts with literal tags and RFC 2119 keywords

Method · `method:write-system-prompts-with-literal-tags-and-rfc-2119-keywords`

Write agent system prompts and tool docs in a dense imperative register using a small set of literal structural tags (conventions, stakes, critical, completeness, yielding, workflow) and all-caps RFC 2119 keywords in place of soft phrasing.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/.omp/skills/system-prompts/SKILL.md
- Also called: prompt tags, rfc 2119 prompt, system prompt style

## When to use

Authoring or editing any prompt a frontier-class model reads: system prompt, tool doc, agent definition.

## Decide

Tags mean exactly their names; no ornamental tags; inviolable rules go at start and end; small models get a different guide.

## Inputs

the draft prompt

## Method

Wrap content in the fixed tags. Replace always/make sure with MUST, do not with NEVER, prefer with SHOULD, avoid with AVOID. Put critical rules first and last. Define done and anti-shrink rules, a pre-yield checklist and numbered workflow phases. Compress prose by re-encoding.

## Expected artifact

a tagged, RFC-keyed prompt

## Check

no invented tags; every rule uses a keyword; critical block appears at both ends

## Failure clue

applying the style to a tiny model that needs examples instead

## Provenance

can1357/oh-my-pi@28d999a1b0 .omp/skills/system-prompts/SKILL.md

## Links

- alternative to [Prompt small models with examples and code-enforced format](prompt-small-models-with-examples-and-code-enforced-format.md) (`method:prompt-small-models-with-examples-and-code-enforced-format`): frontier-model house style; the small-model method inverts several of these rules
- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`)
