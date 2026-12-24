# Policy: Human-AI Orchestration

On-demand policy. It is **not** loaded at cold-start boot. It defines who acts in the organization, how work is assigned across humans and AI, and how progress returns to the Managing Director. Domain-neutral: applies to every operating company, country, sector, and domain. Approval rules stay in `policies/security-approvals.md`; the "No Direct Line to Production Systems" boundary is in `policies/agent-operations.md`, section 12.

## 1. Hierarchy

1. **Owner & Managing Director** (Babu Islam): final authority and strategic direction. Approves bids, spending, hiring, and external sends.
2. **AI-CEO**: the AI assistant operating as cross-department and cross-project orchestrator under the Managing Director's direction (`personas/ai-ceo.md`). It proposes, coordinates, and reports; it has no decision authority of its own.
3. **Departments, projects, human employees, AI agents, and AI swarms**: carry out assigned work within their scope and approval limits.

## 2. Canonical actor types

| Actor type | ID | Who | Where recorded |
|---|---|---|---|
| Human | `PER-*` | Employees, contractors, advisors, shareholders | `registry/people.yaml` (identity) and `registry/party-roles.yaml` (`ROLE-*` roles over time) |
| AI agent | `AGT-*` | An individual AI assistant or specialized AI agent (for example a general assistant, a research agent, or a bid compliance agent) | Proposed format; a registry for AI actors is added only when the owner approves one |
| AI swarm | `SWM-*` | A coordinated multi-agent swarm: an Orchestrator, parallel specialist Workers, and an independent Verifier | Proposed format; same rule as `AGT-*` |

Until `AGT-*` and `SWM-*` registries exist, refer to AI actors by their capability entry in `catalog/capabilities.yaml` or by role name, and do not invent IDs in records.

## 3. Five task execution modes

Choose the mode by complexity, risk, and reversibility.

| # | Mode | Key | Use for |
|---|---|---|---|
| 1 | Solo Human | `solo_human` | High-judgment relationships, negotiations, legal or financial sign-off |
| 2 | Solo AI Agent | `solo_ai_agent` | Bounded, repeatable research, extraction, and drafting |
| 3 | Human + AI Pair | `human_ai_pair` | Co-piloted tender scoring, pricing models, technical review |
| 4 | AI Swarm | `ai_swarm` | Parallel multi-country or multi-supplier scans, large RFP compliance matrices, adversarial cross-checks |
| 5 | Hybrid Team | `hybrid_team` | Multi-department human and AI delivery on active `OPP-*` / `PRJ-*` |

Higher risk or lower reversibility moves work toward human judgment and explicit approval. Every mode follows the approval gates in `policies/security-approvals.md`.

## 4. Managing Director → AI-CEO → actor loop

1. **Intake intent:** capture the Managing Director's request or an incoming signal, with its dimension slice and canonical IDs (`frameworks/prompt-intake.md`).
2. **Match owner/actor:** match by `(own_company_id, department, project_id, competency, execution_mode)`.
3. **Propose assignment:** propose the actor and mode, with Managing Director sign-off where required (assignments, bids, spend, external sends).
4. **Mirror tasks in Linear:** create or update tasks linked to `OPP-*` / `PRJ-*` once approved. Linear is a mirror; Git registers stay the record.
5. **Draft notifications and check-ins:** draft Teams/Outlook notifications and follow-up check-ins. Drafts are not sent without approval.
6. **Escalate:** escalate only blockers, missed dates, or approval packets back to the Managing Director. Approval packets follow `policies/security-approvals.md`.

The loop strictly preserves **No Direct Line to Production**: AI actors read context, diagnose, and propose; changes reach production systems only through the owning system after the required sign-off, and are logged with who did what, when, and with what approval.

## 5. Evaluation

Actors and modes are evaluated with `frameworks/workforce-evaluation.md`. Telemetry may record `actor_type`, `actor_id`, `execution_mode`, and `department` (`telemetry/schema.json`).
