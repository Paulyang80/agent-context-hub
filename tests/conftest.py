from pathlib import Path

import pytest
from typer.testing import CliRunner

SAMPLE_CONFIG = """\
version: 1
project:
  name: "Demo Project"
  description: "A demo project used in tests."
  language: "Python"
goals:
  - "Ship the MVP"
  - "Keep it simple"
constraints:
  - "Local-first, no credentials"
architecture: "Single package, no services."
conventions:
  - "Use type hints everywhere"
commands:
  test: "pytest"
  lint: "ruff check ."
current_focus: "Building the CLI."
targets:
  claude:
    output: CLAUDE.md
  codex:
    output: AGENTS.md
  chatgpt:
    output: briefs/chatgpt-brief.md
  antigravity:
    output: briefs/antigravity-context.md
"""


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """A temporary project directory with a valid ach.yaml."""
    (tmp_path / "ach.yaml").write_text(SAMPLE_CONFIG, encoding="utf-8")
    return tmp_path
