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
