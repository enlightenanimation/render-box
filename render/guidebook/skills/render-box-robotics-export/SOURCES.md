# Sources

Every sentence in this skill was written for it; nothing is copied from these sources. Licences are as each source
states them; "unstated" means only facts were taken and nothing may be re-hosted.

- **ALE task base repository**, https://github.com/agentslastexam/ale-tasks-base, unstated (facts only): the task
  folder (`task.toml`, `instruction.md`, `environment/`, `tests/test.sh` and `verify.py`, `solution/solve.sh`), the
  `assets/` folders, the `1.4+ale.1` keys of `task.toml`, and a separate verifier environment.
- **Orbit task authoring**, https://github.com/agentslastexam/orbit (docs/specs/task-authoring.md), unstated (facts
  only): unknown keys fail, an untagged or `latest` base warns, a reward from 0 through 1.
- **ALE skills, ale-contribute**, https://github.com/agentslastexam/ale-skills, unstated (facts only): reference data
  stays in `tests/` and `solution/`, which the agent never sees; `ale validate` scores the untouched sandbox 0 and the
  oracle 1.
- **Agent's Last Exam benchmark**, https://github.com/rdi-berkeley/agents-last-exam, Apache-2.0 code, CC-BY-4.0 data
  (facts only): the domains and the shape of a task.
- **Harbor task format**, https://docs.harborframework.com/tasks/overview, unstated (facts only): the verifier writes
  its reward under `/logs/verifier/`.
