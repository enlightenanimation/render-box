# Skill-choice evals with should-not-fire cases

Verifier · `verifier:skill-choice-evals-with-should-not-fire-cases`

Runs realistic user prompts against an agent with the skill installed; graders check that the skill was chosen (regex on the tool call), that the output file was rendered as asked, and that an off-domain prompt does not invoke it.

- Source: https://github.com/skulitom/Pixelbolt/blob/e66e33d4559d271990649ed874abb12ea9c3e476/evals/vector-logo-not-pixel/prompt.md
- Also called: negative eval, skill trigger eval, tool_used grader

## Links

- part of [Pixelbolt](../repo/skulitom--pixelbolt.md) (`repo:skulitom/pixelbolt`)
