# Policy: Learning Loop

How the hub learns from outcomes and improves its rules. Domain-neutral: applies to every operating company, country, sector, and domain.

## 1. Cadence

- **Quarterly review** of outcomes, evaluations, and classification health.
- **Ad-hoc review** after a major tender win or loss, or when `unclassified` items or `proposed_new_terms` spike repeatedly.

## 2. Inputs

- Lessons-learned records (`templates/lessons-learned.md`, `LL-*`).
- Decision Register outcomes (`registers/decisions/`, `DEC-*`), including bid/no-bid results and win/loss outcomes.
- Evaluation results and replay cases (`evals/`).
- Telemetry `classification_metrics` and `cascade_metrics` (`telemetry/schema.json`).

## 3. Single-loop learning (improve within current rules)

Tune how existing rules are applied:
- scoring weights in `policies/scoring-rubric.md`;
- review thresholds for `classification_confidence` and `needs_review`;
- Stage-0 filter rules (`policies/agent-operations.md`, section 10);
- subscription sources in `catalog/subscriptions.yaml`.

## 4. Double-loop learning (question the rules themselves)

Question whether the current rules and assumptions are right:
- scoring rubric criteria;
- taxonomy structure (`registry/taxonomy.yaml`);
- focus domains and domain packs;
- the CEO advisor's strategic priorities (`personas/ceo-advisor.md`).

## 5. Governance

- Agents prepare the review and propose changes; they do not apply them on their own.
- Every resulting change ships as an **owner-approved pull request**.
- Every resulting change is logged as a decision in `registers/decisions/` with `decision_type: policy_change` (`templates/decision.md`), including the evidence and the review it came from.
