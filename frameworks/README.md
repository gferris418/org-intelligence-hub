# Frameworks: Portable Agent Runtime Kit

Model-agnostic specifications that let any AI assistant (Grok, Claude, Gemini, an IDE or CLI agent, or a plain web chat) boot from this repository and work the same way. They depend only on the ecosystem: this Git repository, the Neon database, SharePoint/Microsoft 365, and the secret vault. They never depend on an assistant's private memory, chat history, or hidden system context.

## The five core frameworks

| Framework | Purpose | Use it when |
|---|---|---|
| [`frameworks/context-and-memory.md`](context-and-memory.md) | Ecosystem-only context and zero-vendor-memory policy, the "Where Everything Lives" map, cold-start boot sequence, and session-end write-back checklist | Every session, first |
| [`frameworks/prompt-intake.md`](prompt-intake.md) | Standard parsing of any input: intent, dimension slice, canonical IDs, missing fields, hybrid clarification | A new request, email, or document arrives |
| [`frameworks/retrieval-protocol.md`](retrieval-protocol.md) | Fixed five-step retrieval and evidence-grading order | Any question that needs facts or evidence |
| [`frameworks/analytical-methods.md`](analytical-methods.md) | Opportunity hypothesis tree, competitor/incumbent matrix, partnerability scorecard, stakeholder influence map, forecast factor-drift attribution | Analysis, scoring, forecasting, and review |
| [`frameworks/output-contracts.md`](output-contracts.md) | Output envelope for every response and artifact: answer first, provenance, confidence and scales, approval status, write-back links | Before returning any answer or saving any artifact |

## The four on-demand frameworks

| Framework | Purpose | Use it when |
|---|---|---|
| [`frameworks/platform-assessment.md`](platform-assessment.md) | On-demand. Reusable 4-stage Platform & Stack Integration Assessment: capability-based planning, system-of-record dispositions, integration contracts, and weighted fit/gap scoring. Completed assessments live in `catalog/assessments/<platform-slug>.md` | Assessing, adding, upgrading, or retiring a platform or integration (not loaded at cold-start boot) |
| [`frameworks/visual-design.md`](visual-design.md) | On-demand. Information-design rules (Tufte, Gestalt, C4 with `In:`/`Out:` contracts, 4-tier progressive disclosure), the three-tier text-as-code toolchain (Mermaid flows, HTML/SVG posters, Vega-Lite charts), and required traceability metadata. Diagram index: [`diagrams/README.md`](../diagrams/README.md) | Creating, reviewing, or updating a diagram, poster, or chart (not loaded at cold-start boot) |
| [`frameworks/adversarial-review.md`](adversarial-review.md) | On-demand. Devil's Advocate audit method: read-only stance, file-and-line citations, severity levels, audit axes, a "Checked and found sound" section, and a prioritized top-5 fix list | Auditing the repository, a change, a proposal, or an output (not loaded at cold-start boot) |
| [`frameworks/workforce-evaluation.md`](workforce-evaluation.md) | On-demand. Unified evaluation of human employees, AI agents, AI swarms, and hybrid teams: Evaluation-Driven Engineering + Kaizen, OKR + Balanced Scorecard, and Lean Flow, with optional telemetry actor fields | Evaluating actors, execution modes, departments, or combined units (not loaded at cold-start boot) |

## How they compose

```
prompts/bootstrap.md
  -> AGENTS.md -> state/current.md -> frameworks/context-and-memory.md -> (catalog/capabilities.yaml on demand)
  -> frameworks/prompt-intake.md        (understand the request)
  -> skills/<slug>/SKILL.md             (the procedure for the task)
  -> frameworks/retrieval-protocol.md   (gather and grade evidence)
  -> frameworks/analytical-methods.md   (analyse)
  -> frameworks/output-contracts.md     (shape the answer)
  -> state/current.md + state/handoff-log.md + registers (write back)
```

- **Skills** (`skills/*/SKILL.md`) are task procedures: intake, research, scoring, delivery, verification. Frameworks are cross-cutting rules that every skill applies.
- **Scripts** (`scripts/`) provide deterministic steps: `scripts/validate.py` (repository checks), `scripts/normalize_source.py` (canonical URL and `content_hash`), `scripts/score_rubric.py` (weighted fit score), `scripts/score_forecast.py` (forecast errors and Reciprocal Rank Fusion). Each script uses only the Python standard library and works from the command line or as an import. When no shell is available, apply the formulas documented in the script docstrings and in these frameworks.
- **Policies** (`policies/`) remain authoritative. If a framework and a policy disagree, the policy wins and the conflict is reported to the owner.
