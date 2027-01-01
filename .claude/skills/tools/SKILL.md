---
name: tools
description: Utility commands — commit, compile, validate-bib, lint, journal, context-status, deploy, learn.
argument-hint: "[subcommand: commit | compile | validate-bib | lint | journal | context | dashboard | deploy | learn | upgrade] [args]"
allowed-tools: Read,Grep,Glob,Write,Edit,Bash,Agent,Task
---

# Tools

Utility subcommands for project maintenance and infrastructure.

**Input:** `$ARGUMENTS` — subcommand followed by any arguments.

---

## Subcommands

### `/tools dashboard [--open]` — Project Dashboard
Regenerate the project dashboard HTML file.

```bash
python3 scripts/generate_dashboard.py
```

If `--open` is specified (or by default), open the dashboard in the browser:
```bash
open project_dashboard.html
```

The dashboard scans the entire project — paper sections, data, scripts, quality reports, bibliography, plans — and renders an interactive HTML overview. Regenerate it after any significant work.

### `/tools commit [message]` — Git Commit
Stage changes and create a commit. Push, open a PR or merge only on explicit instruction.
- Run git status to identify changes
- Stage relevant files (never stage .env or credentials)
- Run `python3 scripts/score.py --gate commit`. If it fails, stop and report which components pull
  the score below 80. On a project nothing has scored yet it passes with a notice; say so and commit.
- Create commit with descriptive message; note the score when there is one
- The git pre-commit hook (`scripts/install-hooks.sh` installs it) runs scaffold integrity and lint
  checks on every commit, including ones made outside this skill

### `/tools compile [file]` — LaTeX Compilation
Automated multi-pass compilation via latexmk.

For papers:
```bash
cd paper && latexmk [file]
```

For talks:
```bash
cd paper/talks && latexmk [file]
```

Note: `paper/latexmkrc` configures XeLaTeX, TEXINPUTS, and BIBINPUTS. Falls back to manual 3-pass if latexmk is unavailable.

### `/tools validate-bib` — Bibliography Validation
Cross-reference all \cite{} keys in paper and talk files against Bibliography_base.bib.
Report missing entries, unused entries, duplicate keys and UNVERIFIED flags.
Separate key matching from metadata and claim verification. Follow the source checks
in `.claude/agents/librarian.md` for cited works. Report coverage and outstanding
items explicitly. A compiled bibliography alone cannot validate a reference.

### `/tools lint [file|dir]` — Mechanical Code Linting
Run grep-based checks on R/Python/Julia scripts against the coding standards' prohibited patterns. Catches mechanical violations before the coder-critic's judgment review.

```bash
bash .claude/hooks/lint-scripts.sh [target]
```

- **Single file:** `/tools lint scripts/02_estimate.R`
- **Directory:** `/tools lint scripts/` (recursive)
- **Default:** `/tools lint` (lints `scripts/`)

**What it checks (drawn from `.claude/references/coding-standards-*.md`):**

| Check | R | Python | Julia | Severity |
|-------|---|--------|-------|----------|
| Absolute paths | x | x | x | HIGH |
| `setwd()` / `os.chdir()` / `cd()` | x | x | x | HIGH |
| Missing seed (stochastic code) | x | x | x | HIGH |
| `install.packages()` / `pip install` | x | x | | HIGH |
| `rm(list = ls())` | x | | | MEDIUM |
| `T`/`F` literals | x | | | MEDIUM |
| `sapply()` | x | | | MEDIUM |
| `attach()`/`detach()` | x | | | MEDIUM |
| `<<-` global assignment | x | | | MEDIUM |
| `stargazer` / `plyr` | x | | | MEDIUM |
| `set.seed()` position (after line 30) | x | | | MEDIUM |
| Wildcard imports | | x | | MEDIUM |
| `np.random.seed()` global state | | x | | MEDIUM |
| Bare `except:` | | x | | MEDIUM |
| `eval`/`@eval` runtime | | | x | MEDIUM |
| Late `library()`/`import`/`using` | x | x | x | LOW |
| `print()` for status | x | | | LOW |
| `require()` | x | | | LOW |
| `1:n` patterns | x | | | LOW |

**Output:** Findings by file with severity, line number, and fix suggestion. Always advisory (exit 0).

**When to use:**
- Before `/review --code` — catches mechanical violations instantly
- Before commits — quick sanity check
- The coder-critic focuses on judgment (strategy alignment, numerical plausibility, design); this catches the grep-able stuff

### `/tools journal` — Research Journal
Read the append-only research journal. Use `python3 scripts/pipeline.py traces` for a derived view. Never reconstruct scores from Git history.
Shows chronological record of agent actions, phase transitions, scores, decisions.

### `/tools context` — Context Status
Show current context status and session health.
Check context usage, whether auto-compact is approaching, what state will be preserved.

### `/tools deploy` — Deploy Guide Site
Only on explicit request, review the public content, then render the Quarto guide and publish to GitHub Pages.
```bash
cd guide && quarto publish gh-pages --no-browser
```

### `/tools learn` — Extract Learnings
Extract reusable knowledge from the current session. Record project corrections in root `MEMORY.md`; this is for multi-step workflows worth turning into a full skill.

### `/tools upgrade` — Upgrade Clo-Author Infrastructure
Use a **separate clean checkout** of https://github.com/mgao6767/clo-author at the
desired reviewed revision. The paper must be clean. Confirm the previous template commit
or tag from the paper's records. If unknown, show a manual comparison only.

From the paper root, preview with
`python3 ../clo-author/scripts/update_template.py OLD_REV`.
Review the patch, skipped paths and local customizations with the researcher. Only on
approval run the same command with `--apply`. If the client cannot write Git metadata
or skill directories, leave the reviewed command for the researcher.

The script stages only additions and updates to shared infrastructure whose Git version
matches the old template. Never replace directories, delete files or merge unrelated histories.
Review settings, profiles, ignore rules, retired files and skipped changes manually.
Inspect `git diff --cached`, run `python3 scripts/check_scaffold.py`,
`python3 scripts/test_hooks.py` and `python3 scripts/test_scripts.py`.
Report any unresolved changes. Record the new template revision after acceptance.

---

## Bundled Resources (Level 3)

| Resource | Path | When |
|----------|------|------|
| Gotchas | `gotchas.md` | Always — known failure points |

---

## Principles
- **Each subcommand is lightweight.** No multi-agent orchestration needed.
- **Compile uses latexmk.** Handles multi-pass and biber automatically.
- **validate-bib catches drift.** Run before commits to catch broken citations.
- **Upgrade preserves content.** Infrastructure changes, your paper doesn't.
