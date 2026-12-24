# Framework: Output Contracts

version: 1.0

Every agent response and saved artifact follows this envelope. Domain-neutral.

## 1. Response envelope

1. **Answer first.** Start with a short summary that answers the request directly.
2. **Evidence and provenance.** Support key facts with sources and a provenance tier: `verified`, `reported`, or `inferred`. Label analysis as analysis. State what could not be found.
3. **Confidence and scales.** State confidence (`high`, `medium`, `low`). Respect measurement scales (`policies/scoring-rubric.md`): do not average nominal labels, and never combine mixed currencies or units without normalization. Include ISO 4217 currency codes, SI/ISO units, and time zones on deadlines.
4. **Approval gate status.** List pending approvals explicitly. Never claim that a send, write, publication, deletion, or payment happened unless it was approved and actually done. Drafts are labelled as drafts.
5. **Canonical IDs and slice.** Use canonical IDs and state the active dimension slice (`own_company_id`, `country_code`, `domain`).
6. **Write-back and handoff.** End with what was written back to the ecosystem and where: updated `state/current.md`, appended `state/handoff-log.md`, and register records created or proposed, with links. If nothing was written back, say so.

## 2. Artifact contract

Saved records (`OPP-*`, `PRJ-*`, `DEC-*`, `LL-*`, `FCST-*`, `AWD-*`, intelligence notes) must:

- use the matching template in `templates/` and valid frontmatter;
- carry dimension tags with canonical taxonomy slugs, provenance, `confidentiality_tier`, and Business Ontology metadata where applicable;
- pass `scripts/validate.py`;
- be saved in their canonical location (`frameworks/context-and-memory.md`, section 2), never only in chat or assistant memory.

## 3. Example shape

```
<Answer in one to three sentences.>

Evidence: <sources with provenance tiers>
Confidence: <high | medium | low>
Approvals: <pending gates, or "none">
Write-back: <files/records updated, or "none">
```
