"""Keep the instructions given to different agents matched, or recorded as different.

Claude Code reads skills from `.claude/skills/`; Antigravity reads them from
`.agents/skills/`. A difference is deliberate only if it is recorded below with
its reason. Not caught here: files outside these lists, and a passage in a
shared file that is meant for one agent. Review has to catch those.
"""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIRS = (".claude/skills", ".agents/skills")

# Skill name -> why it is on one side only, or differs between the two.
SKILL_DIFFERENCES: dict[str, str] = {}

# Instruction files both agents load. Measured for Claude Code and Antigravity:
# https://github.com/Ciemaar/AgenticRulesAndTools/issues/688
SHARED_FILES: list[str] = ["AGENTS.md"]

# Paths that must be matched or recorded if present, because at most one agent is
# known to load them. CLAUDE.md and GEMINI.md are measured (issue above); the
# .claude paths are from Claude Code's documentation. Antigravity did not load
# .agents/rules files without frontmatter; with frontmatter is untested.
SINGLE_AGENT_PATHS: list[str] = [
    "CLAUDE.md",
    ".claude/CLAUDE.md",
    ".claude/rules",
    "GEMINI.md",
    ".agents/rules",
]

# If either exists, Claude Code reads it instead of AGENTS.md by default.
CLAUDE_FILES = ("CLAUDE.md", ".claude/CLAUDE.md")

# Path from SINGLE_AGENT_PATHS -> why only one agent gets it.
FILE_DIFFERENCES: dict[str, str] = {}

# Path from SINGLE_AGENT_PATHS -> the file it must match (e.g. by symlink).
MATCHED_FILES: dict[str, str] = {}


def _contents(path: Path) -> dict[str, bytes]:
    """Map each file under a path (or the path itself) to its bytes."""
    if path.is_file():
        return {"": path.read_bytes()}
    return {
        str(f.relative_to(path)): f.read_bytes()
        for f in path.rglob("*", recurse_symlinks=True)
        if f.is_file()
    }


def skill_problems(root: Path, recorded: dict[str, str]) -> list[str]:
    """List unrecorded skill differences and stale or unexplained records."""
    sides = [
        {p.name: _contents(p) for p in (root / d).iterdir() if p.is_dir()}
        if (root / d).is_dir()
        else {}
        for d in SKILL_DIRS
    ]
    names = sides[0].keys() | sides[1].keys()
    differing = {n for n in names if sides[0].get(n) != sides[1].get(n)}
    return [
        *(f"unrecorded skill difference: {n}" for n in differing - recorded.keys()),
        *(f"stale skill record: {n}" for n in recorded.keys() - differing),
        *(f"no reason given: {n}" for n, why in recorded.items() if not why.strip()),
    ]


def file_problems(
    root: Path, recorded: dict[str, str], matched: dict[str, str]
) -> list[str]:
    """List unrecorded or mismatched instruction files and stale records."""
    problems = [f"missing: {f}" for f in SHARED_FILES if not (root / f).is_file()]
    for name in SINGLE_AGENT_PATHS:
        if (root / name).exists() and name not in recorded.keys() | matched.keys():
            problems.append(f"unrecorded single-agent file: {name}")
    for name, why in recorded.items():
        if not (root / name).exists():
            problems.append(f"stale file record: {name}")
        elif any(
            _contents(root / name) == _contents(root / f)
            for f in SHARED_FILES
            if (root / f).is_file()
        ):
            problems.append(f"stale file record, no longer differs: {name}")
        if not why.strip():
            problems.append(f"no reason given: {name}")
    for name, other in matched.items():
        if not (root / name).exists() or not (root / other).exists():
            problems.append(f"stale match: {name} and {other}")
        elif _contents(root / name) != _contents(root / other):
            problems.append(f"files differ: {name} and {other}")
    return problems


def hidden_agents_md_problems(root: Path) -> list[str]:
    """List Claude files that stop Claude reading AGENTS.md without including it."""
    shared = (root / "AGENTS.md").read_text()
    return [
        f"hides AGENTS.md from Claude, import it with @: {name}"
        for name in CLAUDE_FILES
        if (root / name).is_file()
        and (text := (root / name).read_text()) != shared
        and not re.search(r"(?<!\S)@\S*AGENTS\.md", text)
    ]


def test_repository_instructions_match():
    assert skill_problems(ROOT, SKILL_DIFFERENCES) == []
    assert file_problems(ROOT, FILE_DIFFERENCES, MATCHED_FILES) == []
    assert hidden_agents_md_problems(ROOT) == []


@pytest.mark.parametrize("agents_text", [None, "other"])
def test_skill_difference_must_be_recorded(tmp_path: Path, agents_text: str | None):
    for directory, text in zip(SKILL_DIRS, ("same", agents_text), strict=True):
        if text is not None:
            (tmp_path / directory / "x").mkdir(parents=True)
            (tmp_path / directory / "x" / "SKILL.md").write_text(text)
    assert skill_problems(tmp_path, {}) == ["unrecorded skill difference: x"]
    assert skill_problems(tmp_path, {"x": "a reason"}) == []


def test_symlinked_skill_matches_and_stale_record_fails(tmp_path: Path):
    (tmp_path / ".claude/skills/x").mkdir(parents=True)
    (tmp_path / ".claude/skills/x/SKILL.md").write_text("same")
    (tmp_path / ".agents").mkdir()
    (tmp_path / ".agents/skills").symlink_to("../.claude/skills")
    assert skill_problems(tmp_path, {}) == []
    assert skill_problems(tmp_path, {"x": "why"}) == ["stale skill record: x"]


def test_instruction_file_problems(tmp_path: Path):
    (tmp_path / "AGENTS.md").write_text("shared")
    assert file_problems(tmp_path, {"CLAUDE.md": "why"}, {}) == [
        "stale file record: CLAUDE.md"
    ]
    (tmp_path / "CLAUDE.md").write_text("claude only")
    assert file_problems(tmp_path, {}, {}) == [
        "unrecorded single-agent file: CLAUDE.md"
    ]
    assert file_problems(tmp_path, {"CLAUDE.md": "why"}, {}) == []
    assert file_problems(tmp_path, {}, {"CLAUDE.md": "AGENTS.md"}) == [
        "files differ: CLAUDE.md and AGENTS.md"
    ]
    (tmp_path / "CLAUDE.md").write_text("shared")
    assert file_problems(tmp_path, {}, {"CLAUDE.md": "AGENTS.md"}) == []
    assert file_problems(tmp_path, {"CLAUDE.md": "why"}, {}) == [
        "stale file record, no longer differs: CLAUDE.md"
    ]


@pytest.mark.parametrize("name", CLAUDE_FILES)
def test_claude_file_must_not_hide_agents_md(tmp_path: Path, name: str):
    (tmp_path / "AGENTS.md").write_text("shared")
    assert hidden_agents_md_problems(tmp_path) == []
    (tmp_path / name).parent.mkdir(exist_ok=True)
    (tmp_path / name).write_text("claude only")
    assert hidden_agents_md_problems(tmp_path) == [
        f"hides AGENTS.md from Claude, import it with @: {name}"
    ]
    (tmp_path / name).write_text("@AGENTS.md\n\nclaude only")
    assert hidden_agents_md_problems(tmp_path) == []
    (tmp_path / name).write_text("shared")
    assert hidden_agents_md_problems(tmp_path) == []
