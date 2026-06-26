# claude-dev-hooks

Reusable [Claude Code](https://claude.com/claude-code) hooks for everyday dev
hygiene. Drop-in, language-aware, safe to run in any repo (each hook no-ops when
its toolchain/condition doesn't apply).

## Hooks

| Hook | Event | What it does |
|------|-------|--------------|
| `hooks/gofmt_edit.py` | `PostToolUse` (Write\|Edit\|MultiEdit) | `gofmt -w` a `.go` file right after Claude edits it. |
| `hooks/gofmt_staged_precommit.py` | `PreToolUse` (Bash) | Before a `git commit`, `gofmt -w` + re-stage any **staged** `.go` files. |

### Why both

The edit-time hook only sees files Claude edits through the Write/Edit tools.
Files brought in by **git operations** — `cherry-pick`, `rebase`, `merge`,
`checkout` — never pass through those tools, so an unformatted file can slip
into a commit that way. The pre-commit hook is the backstop: it formats whatever
is actually staged, right before the commit captures it.

Both are **non-blocking** (always exit 0), only act on `.go` files, and no-op
when `gofmt` isn't on `PATH` or it's not a git repo — safe to leave installed
globally.

## Install

Clone somewhere stable, e.g. `~/.claude/dev-hooks`:

```bash
git clone <this-repo> ~/.claude/dev-hooks
```

Wire into `~/.claude/settings.json` (merge into any existing `hooks` block):

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write|Edit|MultiEdit",
        "hooks": [
          { "type": "command", "command": "/usr/bin/python3 $HOME/.claude/dev-hooks/hooks/gofmt_edit.py" }
        ]
      }
    ],
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          { "type": "command", "command": "/usr/bin/python3 $HOME/.claude/dev-hooks/hooks/gofmt_staged_precommit.py" }
        ]
      }
    ]
  }
}
```

## Extending

Same pattern works for other formatters — add a sibling script and point a
matcher at it:

- Python → `ruff format` / `black` (edit-time on `.py`, pre-commit on staged `.py`)
- JS/TS → `prettier --write`
- Rust → `rustfmt`

Keep them non-blocking and no-op-when-absent so the hook set stays safe to share
across machines and repos.
