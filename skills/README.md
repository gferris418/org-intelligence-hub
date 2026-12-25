# Skills

Skills are small, reusable, step-by-step procedures that let any assistant do a job without prior context. This repository follows the open **Agent Skills** convention: each skill is a folder containing a `SKILL.md` file.

## Convention: `skills/<slug>/SKILL.md`

- `<slug>` is lowercase letters, numbers, and hyphens, and matches the skill's `name`.
- `SKILL.md` starts with YAML frontmatter containing at least:
  - `name` — the skill slug (must equal the folder name)
  - `description` — what the skill does and when to use it
- Optional frontmatter, kept under `metadata`: `version`, `lifecycle_stage`, `type`.
- Optional supporting files (scripts, references) may live in the same folder.
- No flat `skills/*.md` files other than this `README.md`.
- CI (`.circleci/config.yml`) checks these rules.

Example:

```markdown
---
name: example-skill
description: What the skill does and when an agent should use it.
metadata:
  version: "0.1"
  lifecycle_stage: define
---

# Skill: Example
...
```

## Rules

- Each `SKILL.md` is at most **500 lines**; use scripts for fixed, deterministic steps.
- Skills are **domain-neutral**. Country-, sector-, or company-specific details come from `registry/` and `knowledge/domains/` packs, passed in as the active dimension slice.
- Promote a skill to an autonomous agent only when it needs its own tools, loop, or permissions, with a hard turn cap and an independent checker.
- Do **not** bulk-import large generic prompt or skill packs. Add a skill only for a job this system actually performs, and keep it specific to our workflow.

## Lifecycle stages

Each skill records its lifecycle stage in `metadata.lifecycle_stage`. Stages are labels, not folders, so the `skills/<slug>/SKILL.md` layout stays compatible with Agent Skills tooling.

| Stage | Purpose | Skills |
|---|---|---|
| `define` | Intake, clarification, scoping dimensions, creating/updating records | `skills/intake-opportunity/SKILL.md`, `skills/onboard-employee/SKILL.md`, `skills/allocate-identifier/SKILL.md` |
| `research` | Knowledge loop, sourced research, subscriptions, entity resolution | `skills/research-gap/SKILL.md`, `skills/improve-codebase/SKILL.md` |
| `score` | Opportunity scoring against the rubric and pack focus lists | `skills/score-opportunity/SKILL.md` |
| `deliver` | Win-to-delivery handoff, project tracking, email triage | `skills/deliver-project/SKILL.md`, `skills/swap-tool/SKILL.md` |
| `verify` | Output guardrails, rubric checks, failure replay, CI checks | `skills/verify-and-calibrate/SKILL.md`, `skills/audit-identifiers/SKILL.md`, `skills/resolve-identifier/SKILL.md`, `skills/secret-scan-and-rotation/SKILL.md`, `skills/pr-reviewer/SKILL.md` |

## Skill body

After the frontmatter, each skill states: version, type (skill or promoted agent), lifecycle stage, and approval gates. Then: before you start (files to read), steps, output, and stop conditions.

## Adding a skill

1. Confirm the job is repeated often enough to deserve a skill.
2. Create `skills/<slug>/SKILL.md` with `name` and `description` frontmatter and its lifecycle stage.
3. Keep it domain-neutral; reference packs and registries by ID and dimension.
4. List it in `catalog/connectors-skills.md` and in the table above.
5. Owner approval for changes to skills that perform writes or external actions.

## Skill-authoring checklist (PMI Building Blocks)

Use this compact checklist when writing or revising a skill:

1. **Setup:** state the **task** (what the skill does and when to use it), the **role** (persona, if any), the **context** (dimension slice, files to read), and the **inputs** (input types and trust levels, see `frameworks/prompt-intake.md`).
2. **Guidance:** add **examples** (one good and one bad, a few lines each), **constraints** (policies, approval gates, stop conditions), and when to use **interview** clarification for vague requests.
3. **Response shaping:** define the **output format** (`frameworks/output-contracts.md`), **length** and detail, **audience**, **style**, and whether to offer **options**.
4. **Reflection:** require the skill to **explain** key reasoning with sources, **self-check** against policies and `scripts/validate.py`, and note possible **improvements**.

The repository-native engineering skills can be invoked by explicitly reading their `SKILL.md` path from Claude Code or another assistant after `AGENTS.md` startup. They do not require a vendor-specific installation or automatic discovery. See each skill's attribution notice for upstream source and license.

After changing a skill, bump `metadata.version` and re-run related replay cases (`evals/README.md`).
