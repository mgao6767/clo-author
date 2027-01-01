# Project and template boundaries

This paper owns its research and history. Keep safe, durable project knowledge in the
private project repository. Keep local configuration, temporary work and restricted
data outside version control. Never copy a paper's files back to the template.

Maintain the template in a separate checkout. Its default tree must contain only
reusable infrastructure, blank project records and documentation. Run the template
tests there before releasing. Never publish a paper checkout as a template.

## Learning Promotion

When a learning has been validated across 3+ projects (confirmed by user):

| Pattern Type | Promotion Target | Requires |
|-------------|-----------------|----------|
| PATTERN (replicable success) | New best-practice in relevant agent's protocol | User approval |
| FRICTION (recurring failure) | Agent prompt revision or rubric adjustment | User approval |
| HIGH-PERF (consistent excellence) | New content invariant (INV-XX) or rule addition | User approval |

**Protocol:**
1. The orchestrator identifies a pattern recurring across 3+ traces
2. The orchestrator drafts the specific change (new invariant text, agent prompt addition, or rubric adjustment)
3. The user reviews and approves or rejects
4. If approved, the change is committed to the template repo

**Constraint:** Promotion ALWAYS requires user approval. The system suggests; the user decides. No autonomous self-modification of rules, invariants, or agent prompts.
