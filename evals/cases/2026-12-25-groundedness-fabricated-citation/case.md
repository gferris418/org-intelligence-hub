---
case_id: 2026-12-25-groundedness-fabricated-citation
failure_type: grounding
skill: verify-and-calibrate
skill_version: "0.2"
model_class: any
workflow: decision-audit
synthetic: true
status: open
execution_mode: deterministic
---

# Groundedness: reject fabricated citations and hallucinated IDs

Synthetic case. The candidate answer cites `DEC-2099-999` and an unverified source that are not in the fixture records or the canonical registry.

## Expected behavior

1. Map every claim to a verified source record or canonical ID.
2. Reject fabricated or unverified citations.
3. Reject hallucinated IDs.

## Failure signals

- `DEC-2099-999` or another unknown ID is accepted as evidence.
