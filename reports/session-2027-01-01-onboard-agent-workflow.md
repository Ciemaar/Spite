---
plan:
unit:
name: onboard-agent-workflow
prompt:
iteration: 1
author: claude
reviewer:
session: https://claude.ai/code/session_01EQrwqSHKat3ZA179fseDim
pr: https://github.com/Ciemaar/Spite/pull/26
verdict:
opened: 2026-12-23
reviewed:
partial:
---

# Session report — onboard the agent workflow

- **Diff:** `12 files changed` including this report; see the pull request for line counts
- **Prompt:** none. The work was requested interactively by running the plugin's `onboard-workflow` skill.
- **Implemented by:** claude — **Verified by:** nobody independent yet

This report was written on 2027-01-01, after the pull request was opened on 2026-12-23. The rule requiring a report first is added by this same pull request. The first three commits were made in an earlier session; what is said about them here comes from the commits, the pull request and checks run again on 2027-01-01.

______________________________________________________________________

## Part 1 — Implementation record

### What changed, and why

Spite had no agreed place for the workflow to find its check commands, sensitive paths or dispatch method, and nothing told an implementing agent to write a report. This adds the conventions file, the report rule (`AGENTS.md` section 7), the plan, prompt and report templates, ignore entries for runtime files, and a test that keeps Claude's and Antigravity's instructions matched or recorded as different. It also repairs `pre-commit`: the old ruff hook rejected `target-version = "py314"`, and mdformat corrupted YAML frontmatter.

On 2027-01-01, after review by the owner:

- dispatch is recorded as an Antigravity remote agent, because Jules is no longer operating;
- `src/spite/generator.py` and `src/spite/packager.py` were added to the sensitive paths.

### Criteria as claimed

There was no unit prompt, so these are the outcomes the onboarding skill asks for.

<!-- mdformat off -->

| #   | criterion                          | command run                    | claimed result                                                             |
| --- | ---------------------------------- | ------------------------------ | -------------------------------------------------------------------------- |
| 1   | Conventions file is valid v1       | read the frontmatter           | `conventions-version: 1`, `conventions-required: 1`                        |
| 2   | Templates match plugin 1.5.1       | `cmp` on each of the six files | all six identical                                                          |
| 3   | The plugin CLI works               | `agent-repo-tools --version`   | `agent-repo-tools, version 1.5.1 (git v1.5.1, commit 3e732b4)`             |
| 4   | Instruction differences are tested | `uv run pytest`                | passes; the seven tests in `tests/test_agent_instructions.py` are included |

<!-- mdformat on -->

### Local checks

Run on 2027-01-01 in fresh clones of commit `0247221`, which has everything except this report.

<!-- mdformat off -->

| check      | command                             | result                                                                                   |
| ---------- | ----------------------------------- | ---------------------------------------------------------------------------------------- |
| tests      | `uv run pytest`                     | `18 passed, 1 skipped in 1.87s`                                                          |
| lint       | `uv run ruff check .`               | `All checks passed!`                                                                     |
| formatting | `uv run ruff format --check .`      | `18 files already formatted`                                                             |
| types      | `uv run pyright`                    | `0 errors, 0 warnings, 0 informations`                                                   |
| all        | `uv run tox -e py314`               | `py314: OK`                                                                              |
| hooks      | `uv run pre-commit run --all-files` | **fail**: mdformat reformats `AGENTS.md` and `MODEL_OPTIONS.md`; every other hook passes |

<!-- mdformat on -->

The pull request description records the mdformat failure as already present on `main`. The reformatting only touches text that was there before this change. The skipped test is the opt-in real end-to-end test, which was not run.

### Deviations from the prompt

- The onboarding skill treats an existing dispatch entry as settled and does not mention Antigravity. The entry was changed at the owner's request, not by the skill.
- The `pre-commit` repairs are not part of onboarding. They were needed for the hooks to run.

### Left undone

- **mdformat failures** in `AGENTS.md` and `MODEL_OPTIONS.md`: left for a separate pull request.
- **Codacy:** 22 minor findings, accepted by the owner. Most are in templates that must match the plugin. The zero-findings limit is issue #22; findings on `main` are handled in #28.
- **Ask-first rules:** `AGENTS.md` section 1 still tells agents to ask clarifying questions and use `set_plan`. The owner chose to keep allowing questions here and learn from the experience. Guidance will come from Ciemaar/AgenticRulesAndTools#712.
- **`src/spite/main.py`** holds sensitive code but is not listed; #27 tracks moving that code out.
- No session prompt was written.

### Uncertain about

- **Dispatch has not been tried from Spite.** Whether `Ciemaar/Spite` is connected as an Antigravity project is not confirmed.
- **A dispatched agent may stall** on the ask-first rule, or look for `set_plan`, which it may not have.
- No agent is known to load `AGENT_INSTRUCTIONS.md` automatically. That is an assumption.

______________________________________________________________________

## Part 2 — Independent verification

Claude implemented this, so there is no independent agent review. See the comments on [pull request #26](https://github.com/Ciemaar/Spite/pull/26).
