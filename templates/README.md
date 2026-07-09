# Template overrides

The templates that `ach build` uses by default are bundled with the package in
[`src/agent_context_hub/templates/`](../src/agent_context_hub/templates/).

To customize output for **your** project, copy any of them into
`.ach/templates/` at your project root and edit it there:

```bash
mkdir -p .ach/templates
cp path/to/claude.md.j2 .ach/templates/claude.md.j2
```

`ach build` and `ach brief` look in `.ach/templates/` first and fall back to
the bundled defaults, per template file.

Templates are standard [Jinja2](https://jinja.palletsprojects.com/). Available
variables:

| Variable | Contents |
| --- | --- |
| `project` | `name`, `description`, `language`, `repository` |
| `cfg` | the full validated config: `goals`, `constraints`, `architecture`, `conventions`, `commands`, `current_focus`, ... |
| `notice` | the standard "generated file, edit ach.yaml" HTML comment |

Keep templates deterministic — no timestamps or random content — so that
`ach check` can verify generated files.

See [`claude-minimal.md.j2`](claude-minimal.md.j2) in this directory for a
small, commented starting point.
