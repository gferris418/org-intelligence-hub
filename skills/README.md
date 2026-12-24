# Skills

Skills are small, reusable, step-by-step procedures that let any assistant do a job without prior context. Rules:
- Each skill stays **under 500 lines**; use scripts for fixed, deterministic steps.
- Skills are **domain-neutral**. Country-, sector-, or company-specific details come from `registry/` and `knowledge/domains/` packs, passed in as the active dimension slice.
- Promote a skill to an autonomous agent only when it needs its own tools, loop, or permissions, with a hard turn cap and an independent checker.
- Do **not** bulk-import large generic prompt or skill packs. Add a skill only for a job this system actually performs, and keep it specific to our workflow.

## Lifecycle organization

Skills are grouped by the stage of work they support. Stage folders are created when the first skill for that stage is written.

| Stage folder | Purpose | Skills |
|---|---|---|
| `skills/define/` | Intake, clarification, scoping dimensions, creating/updating records | `skills/intake-opportunity.md` (currently at the top level) |
| `skills/research/` | Knowledge loop, sourced research, subscriptions, entity resolution | — |
| `skills/score/` | Opportunity scoring against the rubric and pack focus lists | — |
| `skills/deliver/` | Win-to-delivery handoff, project tracking, email triage | — |
| `skills/verify/` | Output guardrails, rubric checks, failure replay, CI checks | — |

## Skill format

Each skill states at the top: version, type (skill or promoted agent), lifecycle stage, and approval gates. Then: before you start (files to read), steps, output, and stop conditions.

## Adding a skill

1. Confirm the job is repeated often enough to deserve a skill.
2. Place it in the matching stage folder.
3. Keep it domain-neutral; reference packs and registries by ID and dimension.
4. List it in `catalog/connectors-skills.md` and in the table above.
5. Owner approval for changes to skills that perform writes or external actions.
