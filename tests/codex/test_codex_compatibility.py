"""Codex compatibility checks for the skill package.

These tests pin the parts of the skill that differ between Claude Code and
Codex: supported frontmatter, host-neutral installed paths, and non-Claude
agent orchestration language.
"""

from __future__ import annotations

import re
from pathlib import Path


CODEX_ALLOWED_FRONTMATTER_KEYS = {
    "name",
    "description",
    "license",
    "allowed-tools",
    "metadata",
}

CLAUDE_ONLY_RUNTIME_PHRASES = {
    "Task tool",
    "context: fork",
    "Claude vision",
    "Claude Code MCP settings",
    "Sonnet",
    "Haiku",
    "Opus",
}


def _skill_files(repo_root: Path) -> list[Path]:
    return [repo_root / "ads" / "SKILL.md"] + sorted((repo_root / "skills").glob("*/SKILL.md"))


def _runtime_instruction_files(repo_root: Path) -> list[Path]:
    return _skill_files(repo_root) + sorted((repo_root / "agents").glob("*.md"))


def _frontmatter(text: str) -> str:
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.DOTALL)
    assert match, "SKILL.md is missing YAML frontmatter"
    return match.group(1)


def _frontmatter_keys(path: Path) -> set[str]:
    keys = set()
    for line in _frontmatter(path.read_text(encoding="utf-8")).splitlines():
        match = re.match(r"^([A-Za-z0-9_-]+):", line)
        if match:
            keys.add(match.group(1))
    return keys


def test_skill_frontmatter_uses_codex_supported_keys(repo_root):
    failures = []
    for path in _skill_files(repo_root):
        unexpected = _frontmatter_keys(path) - CODEX_ALLOWED_FRONTMATTER_KEYS
        if unexpected:
            failures.append(f"{path.relative_to(repo_root)}: {sorted(unexpected)}")

    assert not failures, "Unsupported Codex frontmatter keys:\n  " + "\n  ".join(failures)


def test_installed_runtime_instructions_are_host_neutral(repo_root):
    failures = []
    for path in _runtime_instruction_files(repo_root):
        text = path.read_text(encoding="utf-8")
        if "~/.claude" in text:
            failures.append(str(path.relative_to(repo_root)))

    assert not failures, "Runtime instructions hard-code ~/.claude paths:\n  " + "\n  ".join(failures)


def test_runtime_instructions_avoid_claude_only_agent_control(repo_root):
    failures = []
    for path in _runtime_instruction_files(repo_root):
        text = path.read_text(encoding="utf-8")
        found = sorted(phrase for phrase in CLAUDE_ONLY_RUNTIME_PHRASES if phrase in text)
        if found:
            failures.append(f"{path.relative_to(repo_root)}: {found}")

    assert not failures, "Runtime instructions contain Claude-only orchestration language:\n  " + "\n  ".join(failures)


def test_public_installers_default_to_public_repository(repo_root):
    install_sh = (repo_root / "install.sh").read_text(encoding="utf-8")
    install_ps1 = (repo_root / "install.ps1").read_text(encoding="utf-8")

    assert 'REPO_URL="https://github.com/AgriciDaniel/claude-ads"' in install_sh
    assert '$RepoUrl = "https://github.com/AgriciDaniel/claude-ads"' in install_ps1
