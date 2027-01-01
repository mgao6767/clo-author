#!/usr/bin/env python3
"""Preview or apply infrastructure changes from a separate trusted template checkout.

clo-author: infrastructure
Run from the paper's root: python3 ../clo-author/scripts/update_template.py OLD_REV [--apply]
"""
import argparse
import os
from pathlib import Path
import subprocess

SOURCE = Path(__file__).resolve().parents[1]
PAPER = Path.cwd().resolve()


def git(root, *args, data=None):
    return subprocess.run(["git", "-C", str(root), *args], input=data,
                          stdout=subprocess.PIPE, check=True).stdout


def tree(root, rev):
    rows = git(root, "ls-tree", "-rz", rev).split(b"\0")
    return {name.decode(): info for row in rows if row for info, name in [row.split(b"\t", 1)]}


def shared(path, info):
    if not info.startswith((b"100644 blob ", b"100755 blob ")):
        return False
    if path in ("AGENTS.md", "CLAUDE.md", ".claude/WORKFLOW_QUICK_REF.md"):
        return True
    if path.startswith((".claude/agents/", ".claude/hooks/", ".claude/rules/",
                        ".claude/skills/", ".agents/skills/", ".githooks/",
                        "templates/", "scripts/deepread_prompts/")):
        return True
    if path.startswith("scripts/") and path.count("/") == 1 and path.endswith((".py", ".sh")):
        blob = git(SOURCE, "cat-file", "blob", info.split()[-1].decode())
        return b"clo-author: infrastructure" in b"\n".join(blob.splitlines()[:15])
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", help="previous template commit or tag")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if any(key in os.environ for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")):
        parser.error("Run outside Git hooks with ordinary working directories.")
    if PAPER == SOURCE or git(PAPER, "rev-parse", "--show-prefix").strip():
        parser.error("Run from the root of a separate paper repository.")
    for root in (SOURCE, PAPER):
        if git(root, "status", "--porcelain"):
            parser.error(f"Review and save outstanding changes first in {root}")

    old = git(SOURCE, "rev-parse", "--verify", "--end-of-options",
              args.baseline + "^{commit}").decode().strip()
    new = git(SOURCE, "rev-parse", "HEAD").decode().strip()
    git(SOURCE, "merge-base", "--is-ancestor", old, new)
    before, after, paper = tree(SOURCE, old), tree(SOURCE, new), tree(PAPER, "HEAD")
    paths = []
    for name, entry in sorted(after.items()):
        previous = before.get(name)
        if entry == previous or not shared(name, entry) or paper.get(name) == entry:
            continue
        target = PAPER / name
        if (paper.get(name) != previous or target.resolve() != target
                or (previous is None and os.path.lexists(target))
                or (previous is not None and not shared(name, previous))):
            print("SKIP customized or conflicting path:", name)
            continue
        paths.append(name)

    print(f"Template {old} -> {new}")
    if not paths:
        print("No applicable updates.")
        return
    patch = git(SOURCE, "--literal-pathspecs", "diff", "--binary", "--no-renames",
                "--no-ext-diff", "--no-textconv", old, new, "--", *paths)
    git(PAPER, "apply", "--check", "--index", data=patch)
    if args.apply:
        git(PAPER, "apply", "--index", data=patch)
        print("Staged for review. Inspect git diff --cached before committing.")
    else:
        print(patch.decode("utf-8", errors="replace"))


if __name__ == "__main__":
    main()
