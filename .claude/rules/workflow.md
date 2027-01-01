# Workflow: Planning, Orchestration, and Dependencies

---

## 1. Plans and Approval

Before a multi-agent pipeline run (`/new-project`, `/analyze`, `/write full`, `/revise`) or a change
spanning many files, write the plan to `quality_reports/plans/YYYY-MM-DD_short-description.md`
(status DRAFT / APPROVED / COMPLETED, approach, files to change, how you'll verify) and get the
user's approval before starting. These runs spend real time and tokens, and plans on disk survive
compaction; the SessionStart hook points back to the active one. Smaller tasks don't need a
written plan.

When a request is ambiguous enough that different readings lead to materially different work,
ask before planning. For a large, vague task, record the answers as a requirements spec
(`templates/requirements-spec.md`, saved under `quality_reports/specs/`), marking each requirement
MUST / SHOULD / MAY and each open point CLEAR / ASSUMED / BLOCKED. Check the root `MEMORY.md` for
`[LEARN]` entries that bear on the task.

---

## 2. The Orchestrator Loop

**After a plan is approved, the orchestrator takes over autonomously.**

### The Dependency-Driven Loop

```
Plan approved → orchestrator activates
  │
  Step 1: IDENTIFY — Check dependency graph, determine which phases can activate
  │
  Step 2: DISPATCH — Launch worker agents (parallel when independent)
  │         Each worker paired with its critic (see agents.md)
  │
  Step 3: REVIEW — Critic evaluates worker output, produces score
  │         If score < 80 → worker fixes → critic re-reviews (max 3 rounds)
  │         If 3 rounds fail → ESCALATE (see agents.md)
  │
  Step 4: VERIFY — Compile, render, run code, check outputs
  │         If verification fails → fix → re-verify (max 2 attempts)
  │
  Step 5: SCORE — `python3 scripts/score.py` (see quality.md)
  │
  └── Score >= threshold?
        YES → Present summary to user
        NO  → Identify blocking components, loop back to Step 2
              After max 5 overall rounds → present with remaining issues
```

### Agent Dispatch Rules

The Orchestrator selects agents by reading `.claude/rules/permissions.md`. Each agent entry declares its PHASE, REQUIRES, and PARALLEL_GROUP. The Orchestrator matches the task to the appropriate PHASE and dispatches the agents whose REQUIRES are satisfied. Before dispatch, it runs PRE-validation per `.claude/rules/lifecycle.md`.

### Parallel Dispatch

Agents in the same PARALLEL_GROUP run concurrently when their REQUIRES are met. See `permissions.md` for the complete parallel group table.

### Limits

- **Worker-critic pairs:** max 3 rounds (then escalate)
- **Overall loop:** max 5 rounds
- **Verification retries:** max 2 attempts
- Never loop indefinitely

### Extended work on an approved objective

Use the existing plan as the task list (see `templates/research-plan.md`). Record approval
and limits in the plan. Point root `MEMORY.md` at it. Break work into dependency-ordered
tasks with expected artifacts and acceptance checks. Never expand the approved scope.

1. Before starting a task, mark it running on disk with its inputs, proposed command,
   attempt count and intended output. On restart check for a live job, partial artifacts
   and changed inputs. Validate existing outputs before rerunning. Preserve prior versions.
2. Run the smallest reproducible step, compare to the acceptance checks, then try to
   disprove the result (sample counts, joins, timing, units, alternative explanation).
   Correct routine execution errors within scope. Keep independent reviews and gates.
3. Record the actual command, outcome, discrepancies, evidence paths and next step
   after each attempt. Update memory at milestones and before stopping. Leave the box
   unchecked until verified. Keep a blocked item's reason and exact decision needed.
4. Defer design, sample, interpretation, referee disagreements and all pipeline approval
   points to the researcher. Continue other ready, approved tasks. Never bypass permissions.
5. Stop a task on the same failure twice or no progress. Keep the limits above across
   interruptions. Stop the run when done, nothing is ready, a global approval or privacy
   issue blocks work, or the agreed time, task or subscription limit is reached.
   Check time before each step. Never poll indefinitely, purchase usage or auto-restart.
6. Report verified outputs and checks, failed or unfinished work, decisions needed and
   the first safe next action. Leave changes local unless explicitly told to commit.

### Simplified Mode (R Scripts / Explorations)

For standalone R scripts, simulations, and explorations — use the simplified loop:

```
Plan approved → implement → run code → check outputs → score → done
```

No multi-agent reviews. Just: write, test, verify quality >= 80.

**Verification Checklist (Simplified):**
- [ ] Script runs without errors
- [ ] All packages loaded at top
- [ ] No hardcoded absolute paths
- [ ] `set.seed()` once at top if stochastic
- [ ] Output files created at expected paths
- [ ] Quality score >= 80

### "Just Do It" Mode

When user says "just do it" / "handle it":
- Skip final approval pause
- Commit only if requested and `python3 scripts/score.py --gate commit` passes
- Still run the full verify-review-fix loop
- Still present the summary

---

## 3. Dependency Graph

**Phases activate by dependency, not sequence. Research is not a waterfall.**

### Phase Dependencies

Phase dependencies are declared in `.claude/rules/permissions.md`. Each agent's REQUIRES field specifies what must exist before it can be dispatched. The PHASE field determines sequencing. The PARALLEL_GROUP field determines which agents can run concurrently.

Re-entry is allowed for all phases except Submission (terminal).

### How It Works

The Orchestrator reads `permissions.md` before dispatching any agent. If an agent's REQUIRES are satisfied, it can activate — regardless of whether earlier phases are "complete."

**Example — entering mid-pipeline:**
You already have data and a draft paper. You can enter at Strategy (skip Discovery) or even at Peer Review (skip Execution). The Orchestrator checks REQUIRES, not phase numbers.

**Example — targeted re-entry:**
A referee says "control for X." The Orchestrator routes back to coder (not through the full pipeline), coder-critic reviews, writer updates, writer-critic reviews the update, then back to peer review.

### Parallel Activation

Agents in the same PARALLEL_GROUP run concurrently when their REQUIRES are met. See `permissions.md` for the complete parallel group table.

---

## 4. Standalone Access

Every skill runs standalone and dispatches its own agents; `/new-project` is the only skill that
always runs the full pipeline.

---

## 5. Context Management

### General Principles
- Prefer intentional `/checkpoint` + `/compact` at natural stopping points over letting auto-compression summarize for you
- Save important context to disk before it's lost
- `/clear` only when context is genuinely polluted

### Context Survival Strategy

**Before `/compact` or session end:**
Run `/checkpoint`. It handles:
1. Update the plan and root `MEMORY.md` (local auto-memory is optional)
2. `SESSION_REPORT.md` append per `logging.md`
3. `quality_reports/research_journal.md` append
4. (Optional) Obsidian project note if `.claude/state/obsidian-config.md` is configured

Also confirm before compaction:
- Active plan is saved to disk in `quality_reports/plans/`
- Open questions are documented

The pre-compact hook reminds you of this checklist.

### Session Recovery

Follow the startup sequence in `AGENTS.md`. The Claude restore hook supplies hints.
The named plan and research journal take precedence over cached state. A completed phase
does not prove the next one was approved.
