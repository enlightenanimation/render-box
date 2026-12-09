# Skill-choice evals with should-not-fire cases

Verifier · `verifier:skill-choice-evals-with-should-not-fire-cases`

Runs realistic user prompts against an agent with the skill installed; graders check that the skill was chosen (regex on the tool call), that the output file was rendered as asked, and that an off-domain prompt does not invoke it.

- Source: https://github.com/skulitom/Pixelbolt/tree/e66e33d4559d271990649ed874abb12ea9c3e476
- Also called: negative eval, skill trigger eval, tool_used grader

## Links

- part of [Pixelbolt](../repo/skulitom--pixelbolt.md) (`repo:skulitom/pixelbolt`): verifier:skill-choice-evals-with-should-not-fire-cases locator names 'skulitom pixelbolt'
