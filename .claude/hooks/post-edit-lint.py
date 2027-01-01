#!/usr/bin/env python3
"""
Post-Edit Lint Hook

Lints an R/Python/Julia script right after Claude edits it and puts any
findings in front of Claude as additionalContext, so a violation such as
setwd() or a missing set.seed() is fixed in the same editing pass instead of
waiting for the coder-critic. Covers content invariants INV-14/15/16/19.
The linting itself lives in lint-scripts.sh.

Hook Event: PostToolUse (matcher: "Edit|Write")
Returns: Exit 0; findings as hookSpecificOutput.additionalContext
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _hooklib import HookError, emit, run  # noqa: E402

SCRIPT_EXTENSIONS = {".R", ".py", ".jl"}
LINTER = Path(__file__).resolve().parent / "lint-scripts.sh"


def body(hook) -> None:
    file_path = hook.require("tool_input.file_path")
    path = Path(file_path)

    if path.suffix not in SCRIPT_EXTENSIONS:
        hook.skip(f"not a script: {path.name}")
    if ".claude" in path.parts:
        hook.skip("scaffold file, not analysis code")
    if not path.exists():
        raise HookError(f"edited file does not exist on disk: {file_path}")
    if not LINTER.exists():
        raise HookError(f"linter missing: {LINTER}")

    # On Windows, bare bash can resolve to the WSL launcher. Prefer Git Bash,
    # which accepts the same drive paths as the Python hook.
    bash = shutil.which("bash") or "bash"
    if sys.platform == "win32" and (git := shutil.which("git.exe")):
        # Git may be in cmd, bin, or a runtime subdirectory such as ucrt64/bin.
        base = Path(git).parent.parent
        if base.name.lower() in ("ucrt64", "mingw64", "mingw32", "clangarm64", "usr"):
            base = base.parent
        git_bash = base / "bin" / "bash.exe"
        if git_bash.is_file():
            bash = str(git_bash)
    result = subprocess.run(
        [bash, LINTER.as_posix(), path.as_posix()],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=8,
    )
    report = result.stdout.strip()
    if result.returncode or not report.startswith("=== LINT REPORT ==="):
        raise HookError(f"lint-scripts.sh failed (exit {result.returncode}): {result.stderr.strip()[:120]}")
    if "Status: CLEAN" in report:
        hook.acted(f"clean: {path.name}")
        return

    emit({
        "hookSpecificOutput": {
            "hookEventName": "PostToolUse",
            "additionalContext": (
                "Lint findings for the file just edited "
                "(content invariants INV-14/15/16/19):\n" + report
            ),
        }
    })
    hook.acted(f"findings: {path.name}")


if __name__ == "__main__":
    run("post-edit-lint", body)
