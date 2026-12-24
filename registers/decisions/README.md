# Decision & Assumption Log

Business decision log for bid/no-bid choices, supplier selections, pursuit priorities, and changes to strategy or policy.

One file per decision: `DEC-<YEAR>-<SEQ>.md` (e.g., `DEC-2026-001.md`).

## Why

Logging **why** each tender was bid or skipped, and the assumptions behind it, prevents future agents from repeating dead ends and sharpens AI CEO advisor recommendations.

## Format

```markdown
---
id: DEC-2026-001
date: YYYY-MM-DD
decided_by: <owner or person>
recommended_by: <assistant/persona, if any>
related_ids: [OPP-..., ENT-BUY-..., PRD-...]
decision: bid | no_bid | pursue | drop | supplier_select | policy_change | other
outcome: pending | won | lost | not_applicable
---

## Decision

## Options considered

## Rationale

## Assumptions (and how each could be checked)

## Evidence (sources with provenance tier)

## Review date / outcome
```

## Rules

- Record the decision at the time it is made, not afterwards.
- Update `outcome` when the result is known so scoring can be recalibrated (`policies/scoring-rubric.md`).
- Do not rewrite past decisions; append a follow-up note or a new decision that supersedes it.

No decisions recorded yet.
