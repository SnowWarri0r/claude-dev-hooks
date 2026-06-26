#!/usr/bin/env python3
"""PreToolUse(Bash) hook: before a `git commit`, auto-gofmt the STAGED .go files
and re-stage them.

Backstop for an edit-time gofmt hook (PostToolUse on Write/Edit): files brought
in by git operations (cherry-pick / rebase / merge / checkout) never pass through
the Edit/Write tools, so an edit-time hook misses them — an unformatted file can
slip into a commit exactly this way. This catches everything at the commit
boundary.

Non-blocking (always exits 0). Only formats files already staged for the commit,
so it never touches unrelated work. Safe in non-Go repos / when gofmt is absent.
"""
import json
import shutil
import subprocess
import sys


def _gofmt() -> str | None:
    return shutil.which("gofmt")


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    cmd = (data.get("tool_input", {}) or {}).get("command", "") or ""
    if "git commit" not in cmd:
        return 0
    gofmt = _gofmt()
    if not gofmt:
        return 0  # Go toolchain not installed → nothing to do
    try:
        root = subprocess.check_output(
            ["git", "rev-parse", "--show-toplevel"], text=True, stderr=subprocess.DEVNULL
        ).strip()
        staged = subprocess.check_output(
            ["git", "diff", "--cached", "--name-only", "--diff-filter=ACM"],
            cwd=root, text=True, stderr=subprocess.DEVNULL,
        ).split()
    except Exception:
        return 0  # not a git repo / git error → don't block the commit
    gofiles = [f for f in staged if f.endswith(".go")]
    if not gofiles:
        return 0
    try:
        bad = subprocess.check_output(
            [gofmt, "-l"] + gofiles, cwd=root, text=True, stderr=subprocess.DEVNULL
        ).split()
    except Exception:
        return 0  # syntax error etc. → let build/vet catch it, don't block commit
    if bad:
        subprocess.run([gofmt, "-w"] + bad, cwd=root)
        subprocess.run(["git", "add"] + bad, cwd=root)
        print(f"[gofmt-precommit] auto-formatted + re-staged: {bad}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
