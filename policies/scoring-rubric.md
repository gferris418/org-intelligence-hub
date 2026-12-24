# Policy: Opportunity Scoring Rubric

Rubric version: 0.2 (provisional — weights are starting defaults proposed for owner review, not calibrated from outcomes)

The repository defines the scoring procedure; AI agents execute scoring and log outcomes to prevent drift. Scores are decision support, not decisions. This core rubric is domain-neutral.

## Focus lists live in domain packs

The focus list (priority buyers, products, sectors) is **not** defined in this core policy. Each domain pack under `knowledge/domains/` may define its own focus list, optionally per `own_company_id`. See `knowledge/domains/README.md`.

- Score "Focus fit" against the focus list of the pack matching the opportunity's `country_code`, `domain`, and `own_company_id`.
- If no pack or focus list applies, mark `focus_status: no_focus_list` and score Focus fit as unknown.
- Opportunities outside the applicable focus list may still be recorded, but are marked `out_of_focus` and not prioritized unless the owner says otherwise.
- A pack may propose weight adjustments for its scope; adjustments take effect only with owner approval and are recorded with a rubric version.

## Step 1: Eligibility screen (pass/fail)

- `own_company_id`, buyer, and product identified (canonical IDs or flagged unresolved).
- Submission deadline not already passed (or unknown → flag).
- No active decision in `registers/decisions/` that disqualifies or excludes it.

## Step 2: Weighted criteria

Each criterion is scored 0–5 with a written justification and sources.

| Criterion | Provisional weight | What to assess |
|---|---|---|
| Focus fit | 20% | Buyer and product are on the applicable pack focus list |
| Technical capability fit | 20% | Requirements match capabilities the own company or its suppliers can deliver |
| Supplier access | 20% | Qualified manufacturers/suppliers known or reachable (`ENT-SUP-*`) |
| Buyer history & relationship | 15% | Past tenders, participation, outcomes with this buyer |
| Timeline feasibility | 15% | Time available before deadline vs. preparation needed |
| Commercial attractiveness | 10% | Estimated value and strategic importance, based on sourced figures only |

**Fit score (0–100)** = sum over criteria of (score / 5) × weight × 100.

Missing information: score the criterion as unknown, state it, and lower confidence rather than guessing.

### Incomplete scores (early-stage opportunities)

When one or more criteria are unknown (common for `signal` or `hypothesis` records), `scripts/score_rubric.py` returns `status: "incomplete"` and `fit_score: null`, and also:

- `partial_score`: the weighted average over the **known** criteria only, scaled to 0-100 (null if every criterion is unknown).
- `score_range`: `[min_possible, max_possible]`: the known contributions, with unknown criteria counted as 0 (minimum) or as their full weight (maximum).

Report `partial_score` together with `score_range` and the unknown criteria, so early-stage opportunities can be ranked transparently. A partial score is not a fit score.

### Reporting bands

Bands are a reporting convention for ranking, not decisions:

| Fit score (0-100) | Band |
|---|---|
| 80-100 | `strong` |
| 60-79.99 | `moderate` |
| 40-59.99 | `weak` |
| below 40 | `poor` |

## Step 3: Confidence and provenance

- Record the provenance tier of the key evidence (`verified`, `reported`, `inferred`).
- Confidence: `high` (mostly verified), `medium` (mixed), `low` (mostly inferred or missing).

## Step 4: Independent check (Evaluator-Optimizer)

Before a score or CEO recommendation is shown for a high-stakes decision, a separate evaluation pass checks it against this rubric: criteria covered, weights applied correctly, justifications sourced, no unsupported claims. The scoring agent does not grade its own output.

## Step 5: Feedback loop

- Record bid/no-bid decisions and win/loss outcomes in `registers/decisions/` (Decision Ontology fields, see `templates/decision.md`).
- Periodically compare outcomes with original scores, per company/country/domain slice; propose weight changes to the owner.
- Change weights only with owner approval, and increment the rubric version.

## Output fields

`own_company_id`, `country_code`, `domain`, `fit_score`, `rubric_version`, `focus_pack`, per-criterion `score` + `justification` + `sources`, `confidence`, `focus_status`, `evaluator_checked` (true/false).

## Measurement scales and data types

Every scored or measured value has a **scale type**. The scale decides which comparisons and arithmetic are valid. Domain-neutral.

| Scale | Meaning | Valid operations | Examples in this hub |
|---|---|---|---|
| **Nominal** | Categories with no order | Count, match, group. Never average, sum, or rank. | `status`, `focus_status`, `org_type`, `article_type`, `source_role`, `rights_status`, dimension tags, canonical IDs |
| **Ordinal** | Ordered categories; gaps between levels are not necessarily equal | Compare, rank, median, min/max. Use averages only with care and never present them as exact quantities. | Rubric criterion scores 0-5, `confidence` (`low` < `medium` < `high`), `confidentiality_tier`, `provenance_tier` |
| **Interval** | Ordered numbers with equal gaps but no true zero | Difference, average. Ratios are not meaningful. | Dates and deadlines (differences in days are meaningful; "twice the date" is not), temperatures |
| **Ratio** | Ordered numbers with equal gaps and a true zero | All arithmetic, including ratios and weighted sums, after units are normalized | `estimated_value` (with `currency`), quantities with units, durations (days until deadline), counts |

### Scoring criteria

| Criterion | Scale | Rule |
|---|---|---|
| Eligibility screen (pass/fail) | Nominal (binary) | Pass or fail only; never added into the fit score |
| Focus fit | Ordinal 0-5 | Anchored definitions required (below) |
| Technical capability fit | Ordinal 0-5 | Anchored definitions required |
| Supplier access | Ordinal 0-5 | Anchored definitions required |
| Buyer history & relationship | Ordinal 0-5 | Anchored definitions required |
| Timeline feasibility | Ordinal 0-5 | Anchored definitions required; derived from a ratio value (days available) |
| Commercial attractiveness | Ordinal 0-5 | Anchored definitions required; based on sourced ratio values (`estimated_value` + `currency`) |
| Fit score (0-100) | Derived weighted aggregate | Treat as a ranking aid, not an exact measurement |
| Confidence | Ordinal | `high`, `medium`, `low` |
| Focus status | Nominal | `in_focus`, `out_of_focus`, `no_focus_list` |

### Key tender and project fields

| Field | Scale / type | Rule |
|---|---|---|
| `deadline`, submission deadlines | Interval (date/time) | Compare and compute days remaining; include an explicit time zone on tender submission deadlines |
| `estimated_value` + `currency` | Ratio + nominal currency code | Compare or sum only within one currency, or after converting with an explicit FX rate and date |
| `status` (opportunity, project) | Nominal | Count and filter only |
| Start/end dates, durations | Interval / ratio (duration) | Durations may be summed; dates may only be differenced |
| Quantities and specifications | Ratio with SI/ISO unit | Never store or compare bare numbers without a unit |

### Rules

- **Anchor ordinal scores before aggregating:** each 0-5 rubric score must follow written, anchored definitions (what 0, 1, 3, and 5 mean for that criterion), with a justification and sources. Only then may scores be combined with the weights into the fit score. Weighted aggregation of anchored ordinal scores is a ranking aid; do not read small differences as precise.
- **Never average or sum nominal codes**, such as status values or category labels.
- **Never sum or compare values across mixed currencies or mixed units** without normalizing first (explicit FX rate and date for currencies; unit conversion for units).
- **Unknown is not zero:** a missing value is recorded as unknown and lowers confidence, as Step 2 states.
- Data type, currency, unit, and timestamp formats: see `policies/information-science.md`, section 16.
