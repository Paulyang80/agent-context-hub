from pathlib import Path

import yaml

from agent_context_hub.cli import app
from agent_context_hub.config import AchConfig, load_config


def test_init_creates_valid_config(runner, tmp_path: Path):
    result = runner.invoke(app, ["init", "--root", str(tmp_path), "--name", "My Project"])
    assert result.exit_code == 0
    config_file = tmp_path / "ach.yaml"
    assert config_file.is_file()
    # The starter file must be valid YAML and pass schema validation.
    raw = yaml.safe_load(config_file.read_text(encoding="utf-8"))
    config = AchConfig.model_validate(raw)
    assert config.project.name == "My Project"
    assert set(config.targets) == {"claude", "codex", "chatgpt", "antigravity"}


def test_init_defaults_name_to_directory(runner, tmp_path: Path):
    result = runner.invoke(app, ["init", "--root", str(tmp_path)])
    assert result.exit_code == 0
    assert load_config(tmp_path).project.name == tmp_path.name


def test_init_refuses_to_overwrite(runner, tmp_path: Path):
    (tmp_path / "ach.yaml").write_text("version: 1\n", encoding="utf-8")
    result = runner.invoke(app, ["init", "--root", str(tmp_path)])
    assert result.exit_code == 1
    assert (tmp_path / "ach.yaml").read_text(encoding="utf-8") == "version: 1\n"


def test_init_force_overwrites(runner, tmp_path: Path):
    (tmp_path / "ach.yaml").write_text("bogus: true\n", encoding="utf-8")
    result = runner.invoke(app, ["init", "--root", str(tmp_path), "--force"])
    assert result.exit_code == 0
    assert load_config(tmp_path).version == 1
