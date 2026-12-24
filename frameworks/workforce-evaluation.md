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

## 7. Unified Scoreboard System

Score every prompt, action, workflow, and milestone where scoring is possible, using the real telemetry each application or tool provides. Scores support review and improvement; they do not by themselves change assignments, approvals, or policies.

### 7.1 Granularity

| `event_level` | Scores |
|---|---|
| `prompt` | One request to an AI assistant or agent and its response |
| `action` | One discrete action, such as a record update proposal, draft, or approval request |
| `tool_call` | One call to a connector, API, script, or platform tool |
| `workflow` | A complete skill run or multi-step process |
| `milestone` | A delivery or project milestone on `OPP-*` / `PRJ-*` |

### 7.2 Telemetry by application or tool

| Application / tool | Typical telemetry | Usual `telemetry_availability` |
|---|---|---|
| GitHub | Commits, pull requests, reviews, Actions runs, check results, timestamps | `native_api`, `webhook` |
| Linear | Issue and project status changes, cycle and due dates, timestamps | `native_api`, `webhook` |
| Microsoft 365 (Outlook / Teams) | Message and meeting metadata, timestamps; content only within approved scope | `log_derived`, `manual` |
| HubSpot | CRM activity and record timestamps (read-first bridge) | `native_api` |
| Cloudflare | Worker logs, request counts, errors, latency | `log_derived` |
| Neon | Run telemetry, query logs, stored telemetry rows | `native_api`, `log_derived` |
| AI assistants, agents, and swarms | Run logs, tool-call traces, eval and replay results, guardrail results | `log_derived`, `manual` |

Check current platform capabilities in `catalog/platform-capabilities.yaml` before relying on a source.

### 7.3 Telemetry availability

`telemetry_availability` is one of `native_api`, `webhook`, `log_derived`, `manual`, or `unavailable`.

- **Never fabricate missing scores.** If telemetry is `unavailable` or incomplete, record the score as null and state why. Do not estimate a score and present it as measured.
- `manual` scores name who recorded them and when.

### 7.4 Identity and time

- **Identity:** `actor_type`, `actor_id`, and `platform_account` (the account or handle on the application that produced the telemetry).
- **Time:** `started_at`, `completed_at`, and `duration_ms`, in ISO 8601 timestamps with time zone.
- **Source:** `application`, `tool_name`, and `telemetry_source` (where the measurement came from).

### 7.5 Composite scoreboard rubric (0–100)

| Component | Weight | Measures |
|---|---|---|
| Grounding / accuracy | 30 | Correct outcome; claims cite sources with provenance tiers |
| Policy / trajectory adherence | 25 | Required steps, approval gates, and stop conditions followed |
| Timeliness | 20 | Completed within the due date or expected duration |
| Efficiency / cost | 15 | Cost and latency per completed task, compared with the baseline for the same event level |
| Zero-violation gate | 10 | Full marks only with zero security, tenant-isolation, or approval violations; any violation sets this component to 0 and flags the event for review |

`score_value` is the weighted sum on `score_scale` `0-100`. A component with missing telemetry is left null and reported as unscored; the scoreboard shows which components were scored rather than filling gaps.

