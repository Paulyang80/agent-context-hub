from pathlib import Path

import pytest

from agent_context_hub.cli import app


@pytest.mark.parametrize("target", ["chatgpt", "codex", "claude", "antigravity"])
def test_brief_prints_target_context(runner, project: Path, target: str):
    result = runner.invoke(app, ["brief", "--target", target, "--root", str(project)])
    assert result.exit_code == 0
    assert "Demo Project" in result.output
    assert "Ship the MVP" in result.output
    assert "Local-first, no credentials" in result.output


def test_brief_chatgpt_is_self_contained(runner, project: Path):
    result = runner.invoke(app, ["brief", "--target", "chatgpt", "--root", str(project)])
    assert result.exit_code == 0
    # The ChatGPT brief is meant to be pasted into a chat with no repo access.
    assert "Copy-paste this brief" in result.output


def test_brief_writes_to_file(runner, project: Path, tmp_path: Path):
    out = tmp_path / "out" / "brief.md"
    result = runner.invoke(
        app, ["brief", "--target", "claude", "--root", str(project), "--output", str(out)]
    )
    assert result.exit_code == 0
    assert "Demo Project" in out.read_text(encoding="utf-8")


def test_brief_rejects_unknown_target(runner, project: Path):
    result = runner.invoke(app, ["brief", "--target", "copilot", "--root", str(project)])
    assert result.exit_code == 1
    assert "Unknown target" in result.output


def test_brief_does_not_touch_built_files(runner, project: Path):
    result = runner.invoke(app, ["brief", "--target", "claude", "--root", str(project)])
    assert result.exit_code == 0
    assert not (project / "CLAUDE.md").exists()
