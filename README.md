# Agent Context Hub

**One source of truth for your AI coding agents.**

If you work with several AI agents on the same project — Claude Code, Codex,
ChatGPT, Antigravity — each one wants its own context file (`CLAUDE.md`,
`AGENTS.md`, a pasted brief, a workspace context). Keeping them in sync by
hand is tedious and they drift apart fast.

Agent Context Hub (`ach`) fixes this with a single `ach.yaml` describing your
project once — goals, constraints, architecture, conventions, commands,
current focus — and generates each agent's context file from it.

## Design principles

- **Local-first.** Everything runs on your machine. No accounts, no telemetry.
- **No credentials.** The tool never asks for, stores, or uses API keys. It is
  fully useful without any.
- **No account integration.** It does not connect to ChatGPT or Claude
  accounts, and it does not scrape browser chats. You bring context to the
  agents, not the other way around.
- **Deterministic output.** Same `ach.yaml` in, byte-identical Markdown out —
  no timestamps, no randomness. That's what makes `ach check` possible.
- **Human-readable.** Generated files are plain Markdown you can read, review,
  and diff like any other file in your repo.

## Install

Requires Python 3.11+.

```bash
pip install agent-context-hub   # once published
# or from source:
git clone https://github.com/paulyang80/agent-context-hub
cd agent-context-hub
pip install -e ".[dev]"
```

## Quick start

```bash
cd your-project
ach init                 # creates a starter ach.yaml
$EDITOR ach.yaml         # describe your project once
ach build                # writes CLAUDE.md, AGENTS.md, briefs/...
```

Need to paste context into a chat?

```bash
ach brief --target chatgpt        # prints a self-contained brief to stdout
ach brief --target claude -o /tmp/brief.md
```

Keep everything honest (great as a pre-commit hook or CI step):

```bash
ach check   # exit 1 if ach.yaml is invalid or generated files drifted
```

## Commands

| Command | What it does |
| --- | --- |
| `ach init` | Create a starter `ach.yaml` (refuses to overwrite without `--force`). |
| `ach build` | Regenerate every enabled target's context file. |
| `ach brief --target chatgpt\|codex\|claude\|antigravity` | Render one agent's context to stdout or a file, without touching built files. |
| `ach check` | Validate `ach.yaml` and fail if any generated file is missing or stale. |

## Targets

| Target | Default output | Meant for |
| --- | --- | --- |
| `claude` | `CLAUDE.md` | Claude Code reads this automatically. |
| `codex` | `AGENTS.md` | Codex and other AGENTS.md-aware tools. |
| `chatgpt` | `briefs/chatgpt-brief.md` | A self-contained brief to paste into a chat with no repo access. |
| `antigravity` | `briefs/antigravity-context.md` | Workspace context for Antigravity. |

Disable a target in `ach.yaml` with `enabled: false`, or change its `output`
path.

## Customizing templates

The bundled templates live in
[`src/agent_context_hub/templates/`](src/agent_context_hub/templates/).
To override one for your project, copy it into `.ach/templates/` in your
project root (e.g. `.ach/templates/claude.md.j2`) and edit it — `ach build`
picks project templates first, bundled defaults second. The top-level
[`templates/`](templates/) directory contains documented examples to start
from.

## Example

See [`examples/gb200-demo/`](examples/gb200-demo/) for a complete `ach.yaml`
and the files it generates.

## Development

```bash
pip install -e ".[dev]"
pytest          # run tests
ruff check .    # lint
```

## License

MIT
