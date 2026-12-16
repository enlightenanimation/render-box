# Render tool calls in each model family's native dialect

Method · `method:render-tool-calls-in-each-model-familys-native-dialect`

Translate one internal tool-call representation into each model family's trained format (Anthropic, Harmony, Hermes, Qwen, Kimi, GLM, Gemma, DeepSeek, MiniMax), and steer away from leaked raw markup.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/docs/toolconv/hermes.md
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
- Also called: harmony, hermes tool format, tool calling formats

## When to use

One harness drives many providers and open-weight models whose tool-call syntax differs.

## Decide

Keep one internal call format; convert at the edge per family; detect and correct leaked markup.

## Inputs

Tool definitions, conversation, target model family.

## Method

Document each dialect's prompt template and call syntax; render history and tool descriptions per dialect; parse replies back; if a reply leaks another dialect's markup, inject a correction steer.

## Expected artifact

Correctly parsed tool calls from every supported model.

## Check

Round-trip tests per dialect; count unparsed calls per model.

## Failure clue

A model emits its trained syntax inside text and the call is lost.

## Provenance

https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/docs/toolconv/

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): method:render-tool-calls-in-each-model-familys-native-dialect provenance names 'can1357 oh my pi'
