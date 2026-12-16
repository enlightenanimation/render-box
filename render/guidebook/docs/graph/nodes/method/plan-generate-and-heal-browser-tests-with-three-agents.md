# Plan, generate and heal browser tests with three agents

Method · `method:plan-generate-and-heal-browser-tests-with-three-agents`

Split browser test writing into a planner that explores the app from a seed test and writes a plan, a generator that turns one plan item at a time into a test by driving the browser, and a healer that runs failing tests and fixes them.

- Source: https://github.com/microsoft/playwright/blob/61be99fb36d639fb774436f3b1a95d86c9069261/docs/src/test-agents-js.md
- First published 2019-11-15 (day; repository created on GitHub) · [source](https://api.github.com/repos/microsoft/playwright)
- Also called: playwright agents, test generator agent, test healer agent, test planner agent

## When to use

A web app (or a page-based render or viewer) needs an end-to-end test suite written and kept green by agents.

## Decide

One agent per role with a restricted tool set; generate one test at a time, never in parallel.

## Inputs

a seed test that opens the app, a plan file location, browser MCP tools

## Method

Planner: run the seed, explore the UI through browser tools, write a markdown plan of scenarios with steps and expected results. Generator: for one plan item, perform the steps live, record locators and assertions, write the spec file, run it. Healer: run the suite, for each failure inspect console, network and snapshots, regenerate locators or fix assertions, rerun; mark a test skipped with a reason when the app is wrong.

## Expected artifact

a plan file and spec files that pass

## Check

the generated specs pass on rerun; healed tests fail for the original regression when reintroduced

## Failure clue

healer weakening assertions to pass; generating many tests in parallel against shared state

## Provenance

microsoft/playwright@61be99fb36 packages/playwright/src/agents/playwright-test-coverage.prompt.md; microsoft/playwright@61be99fb36 packages/playwright/src/agents/playwright-test-generate.prompt.md; microsoft/playwright@61be99fb36 packages/playwright/src/agents/playwright-test-plan.prompt.md; microsoft/playwright@61be99fb36 examples/todomvc/.claude/agents/playwright-test-generator.md; microsoft/playwright@61be99fb36 examples/todomvc/.claude/agents/playwright-test-healer.md; microsoft/playwright@61be99fb36 examples/todomvc/.claude/agents/playwright-test-planner.md; microsoft/playwright@61be99fb36 examples/todomvc/.claude/prompts/playwright-test-heal.md

## Links

- part of [Playwright](../repo/microsoft--playwright.md) (`repo:microsoft/playwright`): method:plan-generate-and-heal-browser-tests-with-three-agents provenance names 'microsoft playwright'
- uses [Playwright](../tool/playwright.md) (`tool:playwright`): method:plan-generate-and-heal-browser-tests-with-three-agents provenance names 'playwright'
