#!/usr/bin/env python3
"""PostToolUse(Write|Edit|MultiEdit) hook: gofmt -w a .go file right after Claude
edits it.

First line of defence: keeps every file Claude directly edits formatted. Pair it
with gofmt_staged_precommit.py, which backstops files brought in by git
operations (cherry-pick / rebase / merge) that never pass through Edit/Write.
"""
import json
import shutil
import subprocess
import sys


def main() -> int:
    try:
        f = (json.load(sys.stdin).get("tool_input", {}) or {}).get("file_path", "") or ""
    except Exception:
        return 0
    if not f.endswith(".go"):
        return 0
    gofmt = shutil.which("gofmt")
    if gofmt:
        subprocess.run([gofmt, "-w", f])
    return 0


if __name__ == "__main__":
    sys.exit(main())
