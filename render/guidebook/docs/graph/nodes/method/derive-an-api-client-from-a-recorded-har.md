# Derive a direct API client from one recorded browser session

Method · `method:derive-an-api-client-from-a-recorded-har`

Record the network traffic once while using a site, find the real endpoints in the HAR, study their request and response shapes offline, and generate a standalone client or CLI that calls them without a browser.

- Source: https://github.com/jackwener/opencli/blob/5ee6512a74cb67cad88e2e5f41c31dac0e22effa/skills/opencli-adapter-author/SKILL.md
- First published 2026-03-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/jackwener/OpenCLI)
- Also called: HAR to API, derive client, reverse engineer site api

## When to use

The same site will be automated many times and browser driving is slow or fragile.

## Decide

Use the browser for the first visit only; replay as HTTP afterwards.

## Inputs

Site, flows to cover, a HAR with response bodies.

## Method

1. Start HAR capture and drive the flows. 2. Separate API calls from assets. 3. Infer parameters, auth and pagination. 4. Generate the client. 5. Test it against live responses.

## Expected artifact

A script, CLI or library calling the endpoints.

## Check

Client output matches what the UI showed for the same inputs.

## Failure clue

Client fails after a while: auth tokens were hard-coded from the recording.

## Provenance

vercel-labs/agent-browser skill-data/derive-client/SKILL.md

## Links

- part of [OpenCLI](../repo/jackwener--opencli.md) (`repo:jackwener/opencli`): graph-locators.json: definition read in jackwener/opencli at 5ee6512a74cb67cad88e2e5f41c31dac0e22effa, skills/opencli-adapter-author/SKILL.md
- part of [agent-browser](../repo/vercel-labs--agent-browser.md) (`repo:vercel-labs/agent-browser`): method:derive-an-api-client-from-a-recorded-har provenance names 'vercel labs agent browser'
