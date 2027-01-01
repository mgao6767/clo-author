# Clo-Author

One private repository per paper. Start with an idea in Claude Code or Codex. Both use the same research workflows, plans, evidence and decisions.

## Start a paper

**GitHub.** Once the clean template is on the default branch and **Settings → Template repository** is enabled, choose **Use this template → Create a new repository**. Choose private and leave **Include all branches** off. Clone the new repository. A fork would bring the template's history with it.

**From a checkout.** Use a clean, reviewed template revision, never a working paper. Run in Git Bash, WSL, macOS or Linux. Choose an unused directory.

```bash
git rev-parse HEAD
mkdir ../loan-spreads &&
  git archive --format=tar --output=../loan-spreads/template.tar HEAD &&
  cd ../loan-spreads && tar -xf template.tar && rm template.tar &&
  git init -b main && git add . && git commit -m "Start loan spreads study"
```

On Windows you can also extract a clean branch ZIP into a new folder and run the Git commands there. Record the printed source commit or the template release tag in [MEMORY.md](MEMORY.md) for upgrades. In the new paper, review the settings and run `bash scripts/install-hooks.sh` once per clone if you want the Git checks. This sets the repository's hooks path.

Use Git, Python 3.10+ as `python3` and Bash for the hooks. On Windows use WSL or Git Bash with UTF-8 Python. Add the analysis language you use (R by default, Python or Julia), XeLaTeX and latexmk when compiling, and Quarto for slides if needed.

## Describe the idea

Start either client in the paper's root after reviewing project instructions, permissions and hooks. Sign in with your existing eligible plan. Confirm subscription login and disable paid overages in the account if applicable. The template requires no API key, second client or scheduled service.

| | Claude Code | Codex |
|---|---|---|
| Start | `claude` and check `/status` | `codex login` with ChatGPT, then `codex` |
| Interview | `/discover interview Do bank funding shocks affect loan spreads?` | `$discover interview Do bank funding shocks affect loan spreads?` |
| Full pipeline | `/new-project [topic]` | `$new-project [topic]` |
| Save progress | `/checkpoint` | `$checkpoint` |

The interview fills in root memory and the [domain profile](.claude/references/domain-profile.md), then records the research specification and choices. You can also edit those files directly. Review the working title, field, analysis language, contribution, data rights and identification before approving a plan. Use only synthetic or permitted data. Keep restricted inputs outside the agent's reach. Git ignores common local data and credentials but cannot control what a client reads or a script prints.

## Switch clients or return months later

Checkpoint in one client, close it and open the **same checkout** in the other. No commit is needed on one machine. Across machines, transfer reviewed project changes through your private repository and restore permitted data separately.

> Resume from MEMORY.md. Check the active plan against the files. Tell me the last verified result, the first ready task and any decision you need from me. Continue within the existing approval.

The plan carries attempts, dependencies and checks. The journal feeds `python3 scripts/pipeline.py status`. Decisions, run records and claim maps stay in `quality_reports/`. Read older session summaries only for missing context. A native chat resume cannot transfer another tool's conversation.

## Extended work

Use the existing skill or give the task directly. Ask for a [plan](templates/research-plan.md), review it and approve a bounded set of tasks. For example, after agreeing on the data and design, send this in either client.

> I approve tasks T1–T3 in quality_reports/plans/spreads.md. Reproduce Table 2 and run the two specified robustness checks. Stop after these tasks or at 07:00 Sydney time tomorrow, whichever comes first. Leave the sample and identification fixed. Record each attempt, including failures, and checkpoint before stopping. Defer substantive decisions, continue independent work and report the evidence and next action. No commits or external calls.

The [workflow](.claude/rules/workflow.md) limits retries and review rounds. Time limits in prompts are best effort. Check permissions in a short trial first. Quotas, approval prompts, sleep and interruptions can end a run. Reopen and verify partial work before continuing. Nothing runs after the client exits.

## Commands

In Codex replace the leading slash with `$` (e.g. `$review --peer`). Select the repository entry in `/skills` if names collide.

| Skill | What It Does |
|-------|-------------|
| `/new-project` | Full pipeline: idea to paper (runs only when you type it) |
| `/discover` | Literature search, data discovery, research interviews |
| `/strategize` | Identification strategy, pre-analysis plan, formal theory |
| `/analyze` | Data analysis (R, Python, Julia) |
| `/write` | Draft paper sections with humanizer pass |
| `/paper-format` | Apply the paper house style: floats, Table 1, wrappers, section order |
| `/review` | Quality review — routes by target (paper, code, peer) |
| `/coherence` | Internal-consistency audit: references, numbers vs. tables, notation |
| `/deepread` | Optional technical read via Codex CLI, explicit opt-in |
| `/explain` | Explainer and quiz for agent-written analysis code |
| `/revise` | R&R cycle: classify referee comments and route fixes |
| `/talk` | Presentations (Quarto RevealJS or Beamer) |
| `/submit` | Journal targeting, replication package, final gate |
| `/tools` | Utilities: commit, compile, validate-bib, journal, deploy, upgrade |
| `/dashboard` | Generate or refresh the single-page HTML project dashboard |
| `/checkpoint` | Save the shared handoff, optionally sync Obsidian |
| `/freeze` | Limit edits to selected directories (Claude hook) |
| `/careful` | Guard destructive shell commands (Claude hook) |

[CLAUDE.md](CLAUDE.md) imports [AGENTS.md](AGENTS.md). Codex entries in `.agents/skills/` point to the original `.claude/skills/` workflows. Claude loads its own hooks, scoped rules and 25 agent roles. Codex uses the role briefs with its available tools. Freeze and careful are advisory in Codex. The shared Git checks work for either client. A self-review cannot replace an independent critic. The existing deep read is optional, runs separate Codex calls and can consume substantial quota. Use `--dry-run` first. Obsidian remains opt-in.

The [quality gates](.claude/rules/quality.md) use critic results in the research journal. Commit, PR and submission thresholds remain 80, 90 and 95. Submission also requires coverage, component floors, replication, coherence and understanding checks. Scores alone cannot establish research validity.

## Update an existing paper

Use `/tools upgrade` or `$tools upgrade`. Keep a separate clean template checkout at the desired revision. From a clean paper repository on a review branch, substitute the last accepted template commit for `OLD_REV`.

```bash
python3 ../clo-author/scripts/update_template.py OLD_REV
# After reviewing the preview
python3 ../clo-author/scripts/update_template.py OLD_REV --apply
git diff --cached
```

Only matching infrastructure and safe additions are staged. No history merge, deletions or automatic commit. Review skipped custom files, settings, profiles, ignore rules and retired paths manually. If the baseline is unknown, compare manually. Run the checks below before accepting changes, then record the new template commit.

## Checks

```bash
python3 scripts/check_scaffold.py
python3 scripts/test_hooks.py
python3 scripts/test_scripts.py
```

In the **template checkout only**, run `python3 scripts/test_template.py` against committed HEAD. It makes disposable Git projects, calculates a synthetic loan spread, tests a failed run and recovery, and exercises update conflicts. Agent handoffs use simulated edits and real scripts. These tests never call a model.

For a live smoke test use a disposable paper. Check Claude's `/memory` and Codex's `/skills`. In Claude save a synthetic T1 result and T2 question with `/checkpoint`. Start a fresh Codex session, ask for both details without supplying them, resolve T2 and use `$checkpoint`. Confirm a fresh Claude session sees the new state and neither repeats T1.

Adapted from [Hugo Sant'Anna's Clo-Author](https://github.com/hugosantanna/clo-author). [MIT license](LICENSE).
