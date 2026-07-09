"""Typer CLI for Agent Context Hub (`ach`)."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from . import __version__
from .config import (
    KNOWN_TARGETS,
    AchConfig,
    ConfigError,
    config_path,
    load_config,
    starter_config_text,
)
from .render import diff_outputs, render_all, render_target, write_outputs

app = typer.Typer(
    name="ach",
    help="Agent Context Hub: one ach.yaml in, agent-specific context files out.",
    no_args_is_help=True,
)

RootOption = Annotated[
    Path | None, typer.Option("--root", help="Project root (defaults to cwd).")
]


def _root(root: Path | None) -> Path:
    return (root or Path.cwd()).resolve()


def _load_or_exit(root: Path) -> AchConfig:
    try:
        return load_config(root)
    except ConfigError as exc:
        typer.secho(str(exc), fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1) from exc


@app.callback()
def main(
    version: Annotated[
        bool, typer.Option("--version", help="Show version and exit.")
    ] = False,
) -> None:
    if version:
        typer.echo(f"agent-context-hub {__version__}")
        raise typer.Exit()


@app.command()
def init(
    name: Annotated[
        str, typer.Option("--name", "-n", help="Project name (defaults to directory name).")
    ] = "",
    root: RootOption = None,
    force: Annotated[
        bool, typer.Option("--force", help="Overwrite an existing ach.yaml.")
    ] = False,
) -> None:
    """Create a starter ach.yaml in the project root."""
    root_dir = _root(root)
    path = config_path(root_dir)
    if path.exists() and not force:
        typer.secho(
            f"{path} already exists. Use --force to overwrite.",
            fg=typer.colors.RED,
            err=True,
        )
        raise typer.Exit(code=1)
    project_name = name or root_dir.name
    path.write_text(starter_config_text(project_name), encoding="utf-8")
    typer.secho(f"Created {path}", fg=typer.colors.GREEN)
    typer.echo("Next: edit ach.yaml, then run `ach build`.")


@app.command()
def build(root: RootOption = None) -> None:
    """Generate context files for every enabled target."""
    root_dir = _root(root)
    config = _load_or_exit(root_dir)
    rendered = render_all(config, root_dir)
    if not rendered:
        typer.secho("No targets enabled in ach.yaml — nothing to build.", fg=typer.colors.YELLOW)
        raise typer.Exit()
    try:
        written = write_outputs(rendered, root_dir)
    except ValueError as exc:
        typer.secho(str(exc), fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1) from exc
    for path in written:
        typer.secho(f"Wrote {path.relative_to(root_dir)}", fg=typer.colors.GREEN)


@app.command()
def brief(
    target: Annotated[
        str,
        typer.Option(
            "--target",
            "-t",
            help=f"Which agent to brief: {'|'.join(sorted(KNOWN_TARGETS))}.",
        ),
    ],
    root: RootOption = None,
    output: Annotated[
        Path | None,
        typer.Option("--output", "-o", help="Write to a file instead of stdout."),
    ] = None,
) -> None:
    """Print (or save) a single agent's context brief without touching built files."""
    if target not in KNOWN_TARGETS:
        supported = ", ".join(sorted(KNOWN_TARGETS))
        typer.secho(
            f"Unknown target '{target}'. Supported: {supported}.",
            fg=typer.colors.RED,
            err=True,
        )
        raise typer.Exit(code=1)
    root_dir = _root(root)
    config = _load_or_exit(root_dir)
    text = render_target(config, target, root_dir)
    if output is not None:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text, encoding="utf-8")
        typer.secho(f"Wrote {output}", fg=typer.colors.GREEN)
    else:
        typer.echo(text, nl=False)


@app.command()
def check(root: RootOption = None) -> None:
    """Validate ach.yaml and verify generated files match it."""
    root_dir = _root(root)
    config = _load_or_exit(root_dir)
    typer.secho("ach.yaml is valid.", fg=typer.colors.GREEN)
    problems = diff_outputs(render_all(config, root_dir), root_dir)
    if problems:
        for rel_path, reason in sorted(problems.items()):
            typer.secho(f"  {rel_path}: {reason}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)
    typer.secho("All generated files are up to date.", fg=typer.colors.GREEN)


if __name__ == "__main__":
    app()
