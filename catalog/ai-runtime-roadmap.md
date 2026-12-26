# AI runtime architecture and delivery roadmap

Status: proposed implementation roadmap; not an operational runtime.

## Architecture and adoption
Retain the vendor-neutral policy/context hub and existing ports. Governance applies across knowledge (canonical entities, documents, relationships), intelligence (retrieval, forecasting, models), application (skills), workflow (orchestration), and infrastructure. Add runtime modules only alongside tested behavior; no empty scaffold or new server required. Existing policies prevail. Native permissions and owner approvals remain mandatory; no custom IAM, production deployment or paid service without approval.

## Delivery gates

Apply the single-owner development assurance profile in [security approvals](../policies/security-approvals.md#free-first-single-owner-development-assurance-profile-pha-82). Use the [free/current-tier capability routing](platforms.md#single-owner-freecurrent-tier-capability-routing-pha-82-2026-12-25). Existing native login and authorized connectors suffice for private development; do not add speculative IAM, extra services or broad assurance gates. Focused regression tests remain required when behavior changes. Full dependency/SBOM and production/expanded-user assurance are separately scoped.
For each substantial change, record intent, spec, plan, test/eval results, review, deployment record and production signals in Git/Linear. Small changes may use the PR and issue instead of separate files. Use failing focused tests before logic changes, then passing tests and existing validation CI. Record commit, model/skill versions and evidence. Deployment approval is separate from merge. Never treat valid JSON as proof of grounded reasoning.

## Incremental work packages
| Package | Proposed implementation surface | Acceptance evidence |
|---|---|---|
| Supply chain | .circleci/config.yml, .github/workflows/validate.yml, requirements-dev.txt | Verified immutable action and image references, dependency hashes, redacted full-history scan; no paid tooling assumed |
| Sync and ingestion | runtime/ingestion, runtime/adapters | Synthetic source revisions, idempotent replay, checkpoint after success, retry and quarantine, confidentiality preservation |
| Hybrid retrieval | runtime/retrieval | Section-aware chunks with document/page/version references; lexical and vector ranking with existing RRF; reject incompatible embeddings, stale policy and unauthorized content; abstain on no evidence |
| Graph retrieval | runtime/retrieval | Canonical entity and edge resolution, bounded recursive SQL traversal, cycle handling, effective dates, evidence per edge; no unauthorized paths |
| Orchestration | runtime/orchestration | Sequential, supervisor, parallel and bounded generator-critic first; hierarchical and peer-to-peer only when justified; deterministic stop and escalation tests |
| Approval | runtime/guardrails | PHA-58 / PHA-100: simulation-only gateway plus signed-receipt verifier and atomic SQLite replay/audit (PR #82). Key lifecycle and bounded validity increment proposed. Owner-controlled key custody, isolated verifier, trusted clock, recovery and independently enforced native permissions remain prerequisites for any live execution. |
| Evaluations | evals/, scripts/, runtime/evals | PHA-59 / AUD-009: `scripts/run_evals.py` replays synthetic fixtures for prompt injection, confidentiality, groundedness, and regression thresholds; deterministic CI is distinct from opt-in `--mode live`; independent live-model evaluator remains adapter-gated |
| Recovery | runtime/observability, runtime/recovery | Redacted run IDs, latency, cost, errors, bounded retries, checkpoint recovery and reconciliation tests |
| Onboarding | registry/, registers/ | Owner-confirmed records, canonical IDs, provenance and confidentiality; no invented data |

## Agent contract
Specify objective, context, input/output, allowed tools, approval boundary, budget, retries, stop condition, verifier and escalation. Existing five human-AI execution modes remain distinct from orchestration topology. Prefer single-agent or deterministic pipelines when sufficient. No unrestricted autonomous decisions. Store context in authorized ecosystem sources, not vendor memory.

## Retrieval and model choices
Use Neon full-text search and pgvector first; full-text ranking is not BM25. Add graph traversal using existing relationship tables only after access and provenance tests. Neo4j and LangGraph are optional candidates, not dependencies. Model routing, prompt/context optimization and caching precede fine-tuning or distillation. WebLLM is an optional local adapter subject to device, network, licensing, privacy and quality assessment. No new vendor adoption implied.

## Sovereign Semantic Backbone and repository-governed delivery

The Org Intelligence Hub aims to transform fragmented knowledge into a governed, portable, evidence-backed semantic backbone for humans and AI agents. Canonical identity, controlled classification, contextual relationships, versioned assertions, effective and recorded time, provenance and applicable policies supply shared meaning. Authorized retrieval provides relevant evidence and explicit uncertainty; consequential actions retain native permissions, applicable approval and traceable outcomes. Eliminate unsupported guessing rather than promise error-free model output.

One logical source of truth means one authoritative writer per data class and common identity and evidence contracts, not one physical database. The repository governs architecture, schemas, migrations, adapters, pipeline definitions, tests, configuration pointers and runbooks. Raw documents, structured intelligence and credentials remain in the approved authoritative stores. Prefer existing PostgreSQL/pgvector, native relational and bounded graph retrieval, document authority and storage routing. Add infrastructure only for a demonstrated unmet need. Preserve the current single-owner model and separate approval of any expanded access or live deployment.

End-to-end delivery connects acquisition, parsing, normalization, identity resolution, evidence-linked persistence, authorized retrieval, reasoning, approval, controlled workflow execution and evaluation. Existing work packages cover these layers; this objective is not a separate platform, database or permission grant.

**Acceptance scenario:** use synthetic document revisions and a sanitized commercial opportunity. Verify acquisition and parsing, exact canonical identity, idempotent replay, correction history, effective/known-time retrieval, scope isolation, exact source-version citations, qualification or abstention on missing/stale/conflicting evidence, simulated approval/action and a redacted outcome trace. Repeat on another authorized model without prior vendor memory. Measure factual support, citation correctness, abstention, retrieval latency/token use, replay integrity and trace coverage on a defined evaluation corpus; record denominators, limitations and evidence. Offline replay and independent live-model results are distinct. Operational acceptance requires actual integration and execution evidence.

**Concept-to-implementation tracking:** record material concept intent, alignment, gaps, decision state, existing Linear work, acceptance criteria and evidence. Distinguish identified, assessed, designed, approved, implemented, verified, integrated, operational and maintained. Reconcile GitHub artifacts and Linear execution records within approved confidentiality scope. Deduplicate, preserve deferred/rejected decisions when material and do not mark work complete solely because it was documented.

## Source concepts
Owner-supplied nine reference images: GenAI project layout; GraphRAG; layered AI delivery; six multi-agent patterns; agentic AI; distillation; RAG; artifact-driven ADLC; WebLLM. Adapted as engineering recommendations, not independently verified product claims. Existing retrieval, portability, orchestration and evaluation policies remain authoritative.
