# Project Delivery Workspaces

One folder per won project: `registers/projects/PRJ-<YEAR>-<SEQ>/`, containing at least `plan.md` created from `templates/project-delivery.md`.

## Rules

- A project is created only from a won opportunity. Record the source `OPP-*` ID.
- Add the project to the master index `registry/projects.yaml`.
- Carry over the dimension tags from the opportunity: `own_company_id`, `country_code`, `sector`, `domain`, `industry`.
- Every project carries its canonical `PRJ-*` ID; email sync, Linear tasks, and telemetry link to it (email subject tag format: `[PRJ-2026-001]`).
- Delivery milestones may be mirrored in Linear; this workspace holds the plan, deliverables, and compliance checkpoints.
- Supplier delays, customer requests, and approvals that need a response are surfaced to the owner; routine chatter is not.
- **Close-out (required):** when a project is completed or closed, capture a lessons-learned review from `templates/lessons-learned.md` (`LL-<YEAR>-<SEQ>`, linked to the `PRJ-*`). See `policies/information-science.md`, section 17.

No projects recorded yet.

- The master project entry and its required `plan.md` share a single logical project UID. Resolve by the native PRJ identifier or `project-plan:PRJ-ID`; the plan file and directory retain their own physical UIDs. The identifier validator checks master/plan correspondence.
