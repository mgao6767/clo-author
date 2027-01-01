# Clo-Author research instructions

This repository belongs to one academic paper in empirical finance or economics.

## Start or resume

For a blind referee assignment, read only the supplied manuscript and review instructions.
Skip project memory, plans and prior reports. Otherwise follow these steps.

1. Read the root `MEMORY.md` and check `git status --short --branch`. Respect uncommitted work.
   For a new idea, fill only known fields, then offer the existing discovery interview.
2. Open the named active plan, then only relevant decisions, data notes, strategy and evidence.
   If absent on an older project, check the latest status in `SESSION_REPORT.md` and candidate plans.
   Never infer approval from file dates, an agent score or a summary. Check the actual plan.
3. Verify outstanding work against files and inputs before resuming. Rebuild derived state with
   `python3 scripts/pipeline.py status` when needed. Skip historical logs at startup.

## Work within the agreed design

- Follow `.claude/rules/workflow.md` for substantial work. Save a plan and get approval before
  pipelines or broad changes. For extended runs use its bounded task loop and existing decision gates.
- Never silently change the question, estimand, sample, variable construction, identification,
  inference or economic interpretation. Record proposed changes and reasons for the researcher.
  Keep null, failed and contradictory results. Never select specifications by significance.
- Use only permitted inputs. Keep credentials, licensed material, observations and sensitive
  outputs out of Git, assistant context, logs, external tools and shared reports. Check access
  and disclosure rules before running scripts. If unclear, block that task and use synthetic fixtures where useful.
  Preserve raw inputs and original reports. Publish, submit or push only on explicit request.
  Use subscription sessions only. Never switch to paid APIs.
- Never invent a citation, estimate, approval, review or executed check. Distinguish planned,
  attempted and verified work. Read `.claude/rules/content-invariants.md` for analysis or writing.
  Run changed code or compile changed TeX. Record checks, discrepancies and unavailable tools.
  `paper/main.tex` governs talks and supplements. Use `.claude/rules/quality.md` for gates.
- Maintain root memory and the plan as work proceeds per `.claude/rules/logging.md`.
  Personal memories, chat transcripts and dashboards are optional aids. Project files govern.

## Using the existing workflows

Use the requested skill in `.claude/skills/<name>/SKILL.md` and its relative resources.
Read the domain profile for field choices. Load relevant rules from `.claude/rules/` on demand.
For analysis or writing, consult content standards and the applicable language reference.
Use paper organization and working paper format for manuscripts, revision for R&R,
understanding for explainers and submission, and agents, permissions and lifecycle for dispatch.
Keep creator and critic separate. Self-checks cannot earn a critic score or a blind review.

In Codex, `$name` selects a project skill. Interpret nested slash commands as the same workflows,
`$ARGUMENTS` as the user's remaining text and project paths relative to the repo root.
Use native tools for questions, planning and file operations. Claude tool lists grant no permissions.
Use the relevant `.claude/agents/` role briefs for independent reviewers where available.
If unavailable, label a self-review, leave required independent gates pending and continue unrelated work.
Honor local `.claude/state/session-guards.json` if present and the patterns in
`.claude/hooks/protect-files.py` before editing. In Codex these are instructions only.
Never launch another CLI automatically. The optional deep read requires explicit authorization.
