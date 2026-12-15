# Refuse off-role work with a role-mismatch gate per subagent role

Method · `method:refuse-off-role-work-with-a-role-mismatch-gate-per-subagent-role`

Give each child agent role (explore, worker, verifier) a deliverable gate checked before any work: if the assignment needs something the role must not do (writing files, judging, fixing), return ROLE_MISMATCH with the right role instead.

- Source: https://github.com/minimax-ai/minimax-code/blob/8928e540d8533886f13cb78687616591cc50fe4c/packages/local-runtime-v2/assets/agents/explore/system-prompt.md.hbs
- First published 2026-06-01 (day; repository created on GitHub) · [source](https://api.github.com/repos/MiniMax-AI/minimax-code)
- Also called: explore role, role mismatch, subagent deliverable gate, verifier role, worker role

## When to use

A parent agent delegates to typed child roles and must keep a judge from fixing what it judges and a reader from writing.

## Decide

Explore reads only; worker produces one bounded deliverable; verifier judges against acceptance criteria and never edits the deliverable.

## Inputs

Role prompts, the assignment text, acceptance criteria.

## Method

1) Before substantive work the child inspects what the assignment requires. 2) If success needs a forbidden action (explore asked to save a file, verifier asked to fix code), stop and return ROLE_MISMATCH naming the role to use. 3) Verifier: inspect the real artifact, run the relevant checks, try failure paths, separate product failures from missing access, report findings with trigger, impact and evidence ordered by severity. 4) Parent routes by default to itself and delegates only bounded pieces.

## Expected artifact

Either a role-appropriate report or an immediate ROLE_MISMATCH with a recommended role.

## Check

Verifier output contains checks run and evidence; no diff appears in files a verifier or explorer touched.

## Failure clue

Verifier quietly patches the code it was judging; explorer writes notes into the repo; speculative style findings with no evidence.

## Provenance

https://github.com/MiniMax-AI/minimax-code/tree/8928e540d8533886f13cb78687616591cc50fe4c/packages/local-runtime-v2/assets/agents/verifier/system-prompt.md.hbs ; explore/, worker/, mavis/system-prompt.md.hbs

## Links

- part of [MiniMax Code CLI](../repo/minimax-ai--minimax-code.md) (`repo:minimax-ai/minimax-code`): method:refuse-off-role-work-with-a-role-mismatch-gate-per-subagent-role provenance names 'minimax ai minimax code'
