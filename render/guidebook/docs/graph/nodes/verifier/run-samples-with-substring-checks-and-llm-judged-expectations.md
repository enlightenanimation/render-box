# Run every sample and judge output by substrings plus model-checked expectations

Verifier · `verifier:run-samples-with-substring-checks-and-llm-judged-expectations`

Each sample declares env vars (skipped with a reason if missing), stdin inputs, must-contain and must-not-contain substrings, and plain-language expectations a judge model checks one by one; results go to log, CSV and Markdown.

- Source: https://github.com/microsoft/agent-framework/blob/f862651e605ec254eb2387b2ddfff46343235a29/dotnet/.github/skills/verify-samples-tool/SKILL.md
- Also called: example smoke test, llm judge for examples, sample verification, verify-samples

## Links

- part of [agent-framework](../repo/microsoft--agent-framework.md) (`repo:microsoft/agent-framework`): verifier:run-samples-with-substring-checks-and-llm-judged-expectations locator names 'microsoft agent framework'
