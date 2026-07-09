from pathlib import Path

from agent_context_hub.cli import app


def test_check_passes_after_build(runner, project: Path):
    assert runner.invoke(app, ["build", "--root", str(project)]).exit_code == 0
    result = runner.invoke(app, ["check", "--root", str(project)])
    assert result.exit_code == 0
    assert "up to date" in result.output


def test_check_fails_when_outputs_missing(runner, project: Path):
    result = runner.invoke(app, ["check", "--root", str(project)])
    assert result.exit_code == 1
    assert "missing" in result.output


def test_check_detects_stale_output(runner, project: Path):
    runner.invoke(app, ["build", "--root", str(project)])
    config = (project / "ach.yaml").read_text(encoding="utf-8")
    (project / "ach.yaml").write_text(
        config.replace("Building the CLI.", "Polishing the release."), encoding="utf-8"
    )
    result = runner.invoke(app, ["check", "--root", str(project)])
    assert result.exit_code == 1
    assert "out of date" in result.output


def test_check_detects_hand_edited_output(runner, project: Path):
    runner.invoke(app, ["build", "--root", str(project)])
    claude = project / "CLAUDE.md"
    claude.write_text(claude.read_text(encoding="utf-8") + "\nmanual edit\n", encoding="utf-8")
    result = runner.invoke(app, ["check", "--root", str(project)])
    assert result.exit_code == 1
    assert "CLAUDE.md" in result.output


def test_check_rejects_invalid_config(runner, tmp_path: Path):
    (tmp_path / "ach.yaml").write_text(
        "version: 1\nproject:\n  name: X\ntargets:\n  copilot:\n    output: C.md\n",
        encoding="utf-8",
    )
    result = runner.invoke(app, ["check", "--root", str(tmp_path)])
    assert result.exit_code == 1
    assert "unknown target" in result.output
