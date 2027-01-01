# Tools Skill -- Gotchas

- `latexmk` handles multi-pass compilation automatically -- don't run xelatex/biber manually unless debugging.
- `validate-bib` separates key matching, metadata checks and claim verification. Report unresolved items.
- Journal selection (`/tools journal`) reads journal-profiles.md -- if the target field isn't profiled, results will be generic.
- Commit skill runs `score.py --gate commit`. Once critics have scored, an aggregate below 80 blocks the commit; before that it passes with a notice.
- The lint subcommand is advisory (exit 0 always). It catches grep-able violations; the coder-critic handles judgment calls.
- `upgrade` previews first. Never substitute a directory copy for a skipped or conflicting update.
- Never stage `.env`, credentials, or `.claude/state/` files in commits.
