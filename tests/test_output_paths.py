import os
from pathlib import Path

import pytest

from agent_context_hub.cli import app
from agent_context_hub.config import TargetConfig
from agent_context_hub.render import _output_path


@pytest.mark.parametrize(
    "bad_output",
    [
        "../escape.md",
        "briefs/../../escape.md",
        "/tmp/escape.md",
        "C:\\escape.md",
        "..\\escape.md",
        "  ",
    ],
)
def test_config_rejects_unsafe_output_paths(bad_output: str):
    with pytest.raises(ValueError):
        TargetConfig(output=bad_output)


def test_build_fails_on_traversal_output(runner, project: Path):
    config = (project / "ach.yaml").read_text(encoding="utf-8")
    config = config.replace("output: CLAUDE.md", "output: ../escape.md")
    (project / "ach.yaml").write_text(config, encoding="utf-8")
    result = runner.invoke(app, ["build", "--root", str(project)])
    assert result.exit_code == 1
    assert not (project.parent / "escape.md").exists()


def test_build_fails_on_absolute_output(runner, project: Path, tmp_path_factory):
    outside = tmp_path_factory.mktemp("outside") / "escape.md"
    config = (project / "ach.yaml").read_text(encoding="utf-8")
    config = config.replace("output: CLAUDE.md", f"output: {outside}")
    (project / "ach.yaml").write_text(config, encoding="utf-8")
    result = runner.invoke(app, ["build", "--root", str(project)])
    assert result.exit_code == 1
    assert not outside.exists()


def test_write_refuses_symlinked_directory_escape(tmp_path: Path):
    root = tmp_path / "project"
    root.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    os.symlink(outside, root / "briefs")
    with pytest.raises(ValueError, match="escapes the project root"):
        _output_path(root, "briefs/chatgpt-brief.md")


def test_nested_relative_output_is_allowed(tmp_path: Path):
    root = tmp_path / "project"
    root.mkdir()
    path = _output_path(root, "briefs/chatgpt-brief.md")
    assert path == root.resolve() / "briefs" / "chatgpt-brief.md"
