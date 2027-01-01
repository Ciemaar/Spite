---
conventions-version: 1
conventions-required: 1
---

# Local Conventions

This file states the values this repository's workflow currently repeats across its templates and commands: the check commands, the dispatch invocation, the sensitive-path list, and how repository identity reaches a prompt.

## 1. The check commands

What this repository runs to verify a unit. Install first with `uv sync --all-extras --dev`.

- all: `uv run tox -e py314` — tests with coverage, lint, format and types; what CI runs
- test: `uv run pytest` — unit and mocked end-to-end tests
- lint: `uv run ruff check .` — lint without rewriting files
- format: `uv run ruff format --check .` — Python formatting without rewriting files
- types: `uv run pyright` — strict type checking of `src`
- hooks: `uv run pre-commit run --all-files` — whitespace, YAML, ruff and Markdown formatting
- real end-to-end (optional): `SPITE_RUN_REAL_E2E=1 uv run pytest tests/test_e2e_real.py -s -v` — needs the GitHub API and a running Ollama

`tox` runs ruff in fixing mode, so it can rewrite files; check `git status` afterwards.
Format Markdown through the hook, not `uv run mdformat`, which lacks the plugins that preserve frontmatter.

## 2. The dispatch invocation

How a unit prompt reaches an implementing agent.

`agent-repo-tools prompt-repos Ciemaar/Spite --prompt-file prompts/<N>-NN-<slug>.md`

The plugin brings dispatch; CLI ok. This starts an Antigravity remote agent, and needs `agy` and `Ciemaar/Spite` connected as an Antigravity project of that name. Delegation is optional: plans, prompts and reports work without it.

## 3. The sensitive-path list

The paths whose modification escalates to a human regardless of test results.

- `src/spite/ingest.py` — handles the GitHub token; filters source for the clean-room boundary
- `src/spite/generator.py` — writes model-generated files to disk; contains the path-traversal check
- `src/spite/packager.py` — creates local repositories and runs git
- `.env` — local settings and possible secrets; ignored by git, must never be committed
- `.github/workflows/` — CI configuration
- `.pre-commit-config.yaml` — check configuration
- `tox.ini` — defines the checks CI runs
- `pytest.ini` — test configuration
- `pyproject.toml` — dependencies, and ruff and pyright settings
- `uv.lock` — locked dependencies
- `.python-version` — interpreter pin
- `AGENTS.md` — agent instructions
- `AGENT_INSTRUCTIONS.md` — agent instructions
- `.claude/` — agent instructions and these conventions
- `.agents/` — agent instructions, if created
- `tests/test_agent_instructions.py` — records deliberate differences between agents

## 4. How repository identity reaches a prompt

Each unit prompt carries it in its `repo:` frontmatter field, as `repo: Ciemaar/Spite`. The prompt that predates this workflow names no repository.

## 5. Templates to copy

- `templates/plans/TEMPLATE.md` -> `plans/TEMPLATE.md`
- `templates/prompts/TEMPLATE.md` -> `prompts/TEMPLATE.md`
- `templates/reports/TEMPLATE.md` -> `reports/TEMPLATE.md`
- `templates/plans/README.md` -> `plans/README.md`
- `templates/prompts/README.md` -> `prompts/README.md`
- `templates/reports/README.md` -> `reports/README.md`

## 6. Runtime files ignore

- `.dispatch-state.json`
- `.claude/.watch-heartbeat`
- `.claude/.watch-status.json`
- `.claude/.open-pr-cache`
- `.claude/.watch-polls-cache`
- `gathered_support_files/`
