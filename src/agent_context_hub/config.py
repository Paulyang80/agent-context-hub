"""Configuration schema and loading for Agent Context Hub.

The single source of truth is an `ach.yaml` file in the project root.
Everything the tool generates is derived from this file, so output is
deterministic: same config in, same Markdown out.
"""

from __future__ import annotations

from pathlib import Path, PurePosixPath, PureWindowsPath

import yaml
from pydantic import BaseModel, Field, field_validator

CONFIG_FILENAME = "ach.yaml"

#: Supported generation targets and their default output paths.
KNOWN_TARGETS: dict[str, str] = {
    "claude": "CLAUDE.md",
    "codex": "AGENTS.md",
    "chatgpt": "briefs/chatgpt-brief.md",
    "antigravity": "briefs/antigravity-context.md",
}


class ConfigError(Exception):
    """Raised when ach.yaml is missing or invalid."""


class ProjectInfo(BaseModel):
    name: str
    description: str = ""
    language: str = ""
    repository: str = ""


class TargetConfig(BaseModel):
    output: str
    enabled: bool = True

    @field_validator("output")
    @classmethod
    def _output_stays_inside_project(cls, value: str) -> str:
        # Generated files must land inside the project root: reject absolute
        # paths (POSIX and Windows forms) and any path that traverses upward.
        if not value.strip():
            raise ValueError("output path must not be empty")
        if PurePosixPath(value).is_absolute() or PureWindowsPath(value).is_absolute():
            raise ValueError(f"output path must be relative to the project root: {value!r}")
        parts = PurePosixPath(value.replace("\\", "/")).parts
        if ".." in parts:
            raise ValueError(f"output path must not contain '..': {value!r}")
        return value


class AchConfig(BaseModel):
    version: int = 1
    project: ProjectInfo
    goals: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)
    architecture: str = ""
    conventions: list[str] = Field(default_factory=list)
    commands: dict[str, str] = Field(default_factory=dict)
    current_focus: str = ""
    targets: dict[str, TargetConfig] = Field(
        default_factory=lambda: {
            name: TargetConfig(output=output) for name, output in KNOWN_TARGETS.items()
        }
    )

    @field_validator("targets")
    @classmethod
    def _known_targets_only(cls, value: dict[str, TargetConfig]) -> dict[str, TargetConfig]:
        unknown = sorted(set(value) - set(KNOWN_TARGETS))
        if unknown:
            supported = ", ".join(sorted(KNOWN_TARGETS))
            raise ValueError(f"unknown target(s): {', '.join(unknown)} (supported: {supported})")
        return value

    def enabled_targets(self) -> dict[str, TargetConfig]:
        return {name: target for name, target in self.targets.items() if target.enabled}


def config_path(root: Path) -> Path:
    return root / CONFIG_FILENAME


def load_config(root: Path) -> AchConfig:
    """Load and validate ach.yaml from *root*."""
    path = config_path(root)
    if not path.is_file():
        raise ConfigError(f"{path} not found. Run `ach init` first.")
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ConfigError(f"{path} is not valid YAML: {exc}") from exc
    if not isinstance(raw, dict):
        raise ConfigError(f"{path} must contain a YAML mapping.")
    try:
        return AchConfig.model_validate(raw)
    except Exception as exc:  # pydantic.ValidationError
        raise ConfigError(f"{path} failed validation:\n{exc}") from exc


STARTER_CONFIG = """\
# Agent Context Hub — single source of truth for your AI agent context.
# Edit this file, then run `ach build` to regenerate all agent context files.
version: 1

project:
  name: "{name}"
  description: "Describe what this project does in one or two sentences."
  language: ""
  repository: ""

# What you are trying to achieve. Every agent sees these.
goals:
  - "Ship the MVP"

# Hard rules agents must respect (privacy, style, scope, ...).
constraints:
  - "Keep changes small and reviewable"

# Free-form architecture notes (Markdown allowed).
architecture: ""

# Coding conventions, naming rules, review habits.
conventions: []

# Frequently used commands, shown to agents as a reference table.
commands: {{}}
#  test: "pytest"
#  lint: "ruff check ."

# What you are working on right now. Update as the project moves.
current_focus: ""

# Where each agent's context file is written. Disable targets you don't use.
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


def starter_config_text(project_name: str) -> str:
    return STARTER_CONFIG.format(name=project_name)
