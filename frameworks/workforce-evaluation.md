# Framework: Workforce, Agent, and Swarm Evaluation

version: 1.0

On-demand framework. It is **not** loaded at cold-start boot. It evaluates every actor type fairly with explicit, comparable measures. Actor types and execution modes are defined in `policies/human-ai-orchestration.md`. Evaluation informs proposals; it does not by itself change assignments, weights, or policies.

## 1. Principles

- Compare like with like: report by actor type, execution mode, department, and dimension slice.
- Measure outcomes and process, not activity volume.
- Use evaluation to improve the system (skills, routing, handoffs), not to rank people on a single number.
- Human evaluation respects privacy: HR details stay in scoped SharePoint folders (`policies/workspace-layout.md`).

## 2. AI agents and swarms (Evaluation-Driven Engineering + Kaizen)

| Measure | What it checks |
|---|---|
| Outcome accuracy and provenance grounding | Results are correct and each claim cites a source with a provenance tier |
| Trajectory compliance | Required steps ran, approval gates were respected, stop conditions were honored (`evals/README.md`) |
| `pass^k` repeatability | All k repeated runs of a critical case pass |
| Andon flag / override rate | How often humans or agents flag or override the output |
| Cost and latency per completed task | Resources used per task that reached a correct, accepted result |
| Security and tenant violations | Must be zero: no secret exposure, no cross-company leakage, no approval bypass |

Kaizen: each failure becomes a root-cause fix and a permanent replay case, and small improvements are re-measured.

## 3. Human employees (OKR + Balanced Scorecard)

| Measure | What it checks |
|---|---|
| Milestone timeliness | Milestones delivered by their due dates |
| Quality / rework rate | Share of deliverables returned for rework |
| Commercial and delivery outcomes | Contribution to `OPP-*` wins and `PRJ-*` acceptance |
| Review and approval turnaround | Time to review and approve AI approval packets |

Use objectives and key results for goals, and a balanced scorecard across timeliness, quality, outcomes, and collaboration.

## 4. Combined and swarm units (Lean Flow)

| Measure | What it checks |
|---|---|
| End-to-end cycle time | Time from intake to accepted outcome across all actors |
| Handoff drop-offs | Items lost, stalled, or duplicated at handoffs between actors |
| Human-override ratio | How often humans change AI proposals |
| Cost-to-outcome ROI | Total cost relative to accepted outcomes |

## 5. Telemetry fields

`telemetry/schema.json` has optional fields for actor evaluation: `actor_type` (`human`, `ai_agent`, `ai_swarm`, `hybrid_team`), `actor_id`, `execution_mode` (`solo_human`, `solo_ai_agent`, `human_ai_pair`, `ai_swarm`, `hybrid_team`), and `department`. Existing telemetry records remain valid.

## 6. Reporting

- Report per slice (`own_company_id`, `country_code`, `domain`) so aggregates do not hide weak slices.
- Visuals follow `frameworks/visual-design.md`: see `diagrams/posters/workforce-performance-dashboard.html` and `diagrams/charts/actor-performance.vl.json`. Until live telemetry is connected, dashboards show clearly labeled example data.
