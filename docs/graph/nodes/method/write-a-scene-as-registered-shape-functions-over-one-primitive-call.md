# Write a scene as registered shape functions over one primitive call

Method · `method:write-a-scene-as-registered-shape-functions-over-one-primitive-call`

A model writes a scene as a small library of named, parameterised Python functions that compose primitives with transforms and loops; one primitive call is bound to a backend (Mitsuba, Minecraft, neural, Three.js), so the same program renders in several engines.

- Source: https://github.com/zzyunzhi/scene-language/blob/0942b1a72ac340583d5dfa692061a56c82bf1c86/README.md
- First published 2024-10-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/zzyunzhi/scene-language)
- Also called: engine agnostic scene program, library_call register, scene language, shape program dsl
- 'scene language' also names, in rank order: `repo:zzyunzhi/scene-language`

## When to use

Generating a structured 3D scene from text or an image with an LLM.

## Decide

Express hierarchy as functions; compute alignments from measured bounds after transforms; keep engine-specific code behind the primitive call.

## Inputs

Text or image prompt, the DSL header (types, helpers), worked oracle examples.

## Method

Prompt with the DSL stub and example programs; the model registers part functions (book, books, desk) and a root; place children by computing max or min bounds after transforming; render with the chosen backend; optionally convert the program to Three.js or Minecraft blocks.

## Expected artifact

A Python scene program and renders from one or more engines.

## Check

Program executes; spatial assertions (attach, align, bound, component counts) on library calls pass; render matches the prompt.

## Failure clue

Centers computed before transforms; floating parts from wrong bounds.

## Provenance

zzyunzhi/scene-language scripts/prompts (engine_utils.py, dsl_utils.py, oracle_*.py, assert_utils.py)

## Links

- part of [The Scene Language](../repo/zzyunzhi--scene-language.md) (`repo:zzyunzhi/scene-language`): method:write-a-scene-as-registered-shape-functions-over-one-primitive-call provenance names 'zzyunzhi scene language'

## Linked from

- [Scene program spatial assertions](../verifier/scene-program-spatial-assertions.md) (`verifier:scene-program-spatial-assertions`) verifies this
