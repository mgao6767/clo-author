#!/usr/bin/env python3
"""Check a committed template release. Run only in the template checkout.

clo-author: infrastructure
Real Git, hooks and synthetic calculations. Simulated handoffs, no model calls.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
ENV = dict(os.environ, GIT_AUTHOR_NAME="Fixture", GIT_COMMITTER_NAME="Fixture",
           GIT_AUTHOR_EMAIL="fixture@example.org", GIT_COMMITTER_EMAIL="fixture@example.org",
           PYTHONUTF8="1")


def run(root, *args, **kwargs):
    return subprocess.run(args, cwd=root, env=ENV, text=True, capture_output=True,
                          encoding="utf-8", timeout=60, **kwargs)


def git(root, *args):
    proc = run(root, "git", "-c", "commit.gpgSign=false", *args)
    if proc.returncode:
        raise RuntimeError(proc.stderr + proc.stdout)
    return proc.stdout.strip()


def commit(root):
    git(root, "add", "-A")
    git(root, "commit", "-qm", "Fixture")


def fresh(tmp, name):
    project = tmp / name
    archive = tmp / (name + ".tar")
    git(ROOT, "archive", "--format=tar", "--output", str(archive), "HEAD")
    with tarfile.open(archive) as tar:
        for item in tar:
            if (not (item.isdir() or item.isfile())
                    or not (project / item.name).resolve().is_relative_to(project.resolve())):
                raise ValueError(item.name)
        tar.extractall(project, **({"filter": "data"} if hasattr(tarfile, "data_filter") else {}))
    git(project, "init", "-q", "-b", "main")
    git(project, "config", "core.hooksPath", ".unused-hooks")
    commit(project)
    return project


class Template(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.paper = fresh(self.tmp, "Loan spreads")

    def test_snapshot_and_discovery(self):
        root = self.paper
        self.assertEqual(git(root, "rev-list", "--count", "HEAD"), "1")
        self.assertFalse(git(root, "remote"))
        self.assertFalse(git(root, "status", "--porcelain"))
        self.assertEqual(git(root, "ls-files"), git(ROOT, "ls-tree", "-r", "--name-only", "HEAD"))
        for area in ("data", "quality_reports", "master_supporting_docs"):
            self.assertFalse([f for f in (root / area).rglob("*") if f.is_file() and f.name != ".gitkeep"])
        for path in ("docs", "paper/main.tex", "project_dashboard.html", ".env", ".claude/settings.local.json"):
            self.assertFalse((root / path).exists())
        self.assertEqual([f.name for f in (root / ".claude/state").iterdir()], ["obsidian-config.md.example"])
        self.assertNotIn("@", (root / "Bibliography_base.bib").read_text())
        self.assertNotIn("\n## ", (root / "SESSION_REPORT.md").read_text())
        self.assertIn("- Active plan: none", (root / "MEMORY.md").read_text())
        self.assertNotIn("[LEARN:", (root / "MEMORY.md").read_text())
        for name in ("data/raw/loans.csv", "data/cleaned/panel.csv", "master_supporting_docs/paper.pdf",
                     ".env.local", ".claude/settings.local.json", "quality_reports/session_logs/test.md"):
            self.assertEqual(run(root, "git", "check-ignore", "-q", name).returncode, 0, name)
        self.assertIn("@AGENTS.md", (root / "CLAUDE.md").read_text())
        skills = {f.parent.name for f in (root / ".claude/skills").glob("*/SKILL.md")}
        self.assertEqual(skills, set("analyze careful checkpoint coherence dashboard deepread "
                                     "discover explain freeze new-project paper-format review "
                                     "revise strategize submit talk tools write".split()))
        self.assertEqual(len(list((root / ".claude/agents").glob("*.md"))), 25)
        self.assertEqual(skills, {f.parent.name for f in (root / ".agents/skills").glob("*/SKILL.md")})
        for name in skills:
            directory = root / ".agents/skills" / name
            entry = (directory / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn(f"name: {name}\n", entry)
            self.assertIn(f".claude/skills/{name}/SKILL.md", entry)
            if name in ("deepread", "new-project"):
                self.assertIn("allow_implicit_invocation: false", (directory / "agents/openai.yaml").read_text())
        check = run(root, sys.executable, "scripts/check_scaffold.py")
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

    def test_interrupted_handoff(self):
        # Simulate a Claude checkpoint, a new Codex session, then Claude's real restore hook.
        root = self.paper
        memory = root / "MEMORY.md"
        active = "quality_reports/plans/spreads.md"
        plan = root / active
        memory.write_text(memory.read_text().replace("[Working title]", "Loan spreads")
                          .replace("Active plan: none", "Active plan: " + active))
        plan.write_text("Status: APPROVED\n- [x] T1 sample completed\n- [ ] T2 running: estimate gap\n"
                        "- [ ] T3 check inference\n")
        for i in range(4):
            (plan.parent / f"other{i}.md").write_text("Status: DRAFT\n- [ ] unrelated\n")
        (root / "data/raw/loans.csv").write_text("group,bp\nA,110\nA,160\nB,90\nB,130\n")
        script = root / "scripts/gap.py"
        script.write_text("import csv, statistics\nfrom pathlib import Path\n"
                          "rows = list(csv.DictReader(Path('data/raw/loans.csv').read_text().splitlines()))\n"
                          "def avg(g): return statistics.mean(int(x['bp']) for x in rows if x['group']==g)\n"
                          "Path('quality_reports/gap.txt').write_text(str(avg('A')-avg('B')))\n"
                          "raise SystemExit(1)\n")
        self.assertEqual(run(root, sys.executable, str(script)).returncode, 1)
        self.assertIn(active, memory.read_text())
        self.assertIn("T2 running", plan.read_text())
        self.assertEqual((root / "quality_reports/gap.txt").read_text(), "25")
        script.write_text(script.read_text().split("raise SystemExit")[0])
        self.assertEqual(run(root, sys.executable, str(script)).returncode, 0)
        self.assertEqual((root / "quality_reports/gap.txt").read_text(), "25")
        plan.write_text(plan.read_text().replace("[ ] T2 running", "[x] T2 verified")
                        + "T2 attempt 1 exited 1. Retry matched 135 - 110 = 25 bp.\n")
        memory.write_text(memory.read_text().replace("Next action:", "Next action: T3 check inference"))
        (root / "quality_reports/research_journal.md").write_text(
            "### 2026-01-01 12:00 - coder\n**Phase:** Execution\n**Score:** N/A\n"
            "**Verdict:** Synthetic gap 25 bp\n**Report:** quality_reports/gap.txt\n")
        state = run(root, sys.executable, "scripts/pipeline.py", "status")
        self.assertEqual(state.returncode, 0, state.stderr)
        self.assertEqual(json.loads(state.stdout)["phase"], "Execution")
        restore = subprocess.run(
            [sys.executable, ".claude/hooks/post-compact-restore.py"], cwd=root,
            env=dict(ENV, CLAUDE_PROJECT_DIR=str(root), HOME=str(self.tmp), USERPROFILE=str(self.tmp)),
            text=True, capture_output=True, input='{"source":"resume"}', timeout=20)
        self.assertEqual(restore.returncode, 0, restore.stderr)
        self.assertIn("T3 check inference", restore.stdout)
        self.assertNotIn("unrelated", restore.stdout)
        self.assertIn("attempt 1 exited 1", plan.read_text())
        self.assertIn("T3 check inference", memory.read_text())

    def test_update(self):
        paper = self.paper
        source = fresh(self.tmp, "Example release")
        old = git(source, "rev-parse", "HEAD")
        protected = ("MEMORY.md", "SESSION_REPORT.md", "paper/main.tex", "scripts/loan.py",
                     "quality_reports/plans/a.md", "Bibliography_base.bib", ".claude/settings.json",
                     ".claude/references/domain-profile.md", ".claude/skills/write/SKILL.md")
        for name in protected:
            (paper / name).write_text("paper customization\n")
            (source / name).write_text("upstream edit\n")
        with (paper / ".gitignore").open("a", encoding="utf-8") as rules:
            rules.write("templates/local.md\n")
        commit(paper)
        head = git(paper, "rev-parse", "HEAD")
        (paper / "data/raw/input.csv").write_text("ignored\n")
        skill = ".claude/skills/discover/SKILL.md"
        (source / skill).write_text("new discovery workflow\n")
        (source / "templates/new.md").write_text("template addition\n")
        (source / "templates/local.md").write_text("upstream file\n")
        (paper / "templates/local.md").write_text("ignored customization\n")
        commit(source)
        args = (sys.executable, str(source / "scripts/update_template.py"), old)
        preview = run(paper, *args)
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertIn("SKIP", preview.stdout)
        self.assertFalse(git(paper, "status", "--porcelain"))
        (paper / skill).write_text("unsaved work\n")
        self.assertNotEqual(run(paper, *args, "--apply").returncode, 0)
        self.assertEqual((paper / skill).read_text(), "unsaved work\n")
        git(paper, "restore", "--", skill)
        applied = run(paper, *args, "--apply")
        self.assertEqual(applied.returncode, 0, applied.stderr)
        self.assertEqual(git(paper, "diff", "--cached", "--name-only").splitlines(), [skill, "templates/new.md"])
        self.assertEqual(git(paper, "rev-parse", "HEAD"), head)
        self.assertEqual((paper / "data/raw/input.csv").read_text(), "ignored\n")
        self.assertEqual((paper / "templates/local.md").read_text(), "ignored customization\n")
        for name in protected:
            self.assertEqual((paper / name).read_text(), "paper customization\n")


if __name__ == "__main__":
    unittest.main()
