# Policy: Tender Scoring Rubric

Rubric version: 0.1 (provisional — weights are starting defaults proposed for owner review, not calibrated from outcomes)

The repository defines the scoring rubric and focus list; AI agents execute scoring and log outcomes to prevent drift. Scores are decision support, not decisions.

## Focus list

| Focus domain | Buyers / products |
|---|---|
| Bangladesh Navy / Maritime | `ENT-BUY-BD-NAVY`, `ENT-BUY-BD-BCG`, `ENT-BUY-BD-MOS` |
| Bangladesh Government Ministries & Agencies | `ENT-BUY-BD-MOD`, `ENT-BUY-BD-MHA`, `ENT-BUY-BD-DGDP` |
| Defense, Radar & Security Equipment | `PRD-MAR-COASTAL-RADAR`, `PRD-MAR-VTS`, `PRD-SEC-BORDER-SURV`, `PRD-DEF-COMMS` |

Tenders outside the focus list may still be recorded, but are marked `out_of_focus` and not prioritized unless the owner says otherwise.

## Step 1: Eligibility screen (pass/fail)

- Buyer and product identified (canonical IDs or flagged unresolved).
- Submission deadline not already passed (or unknown → flag).
- No known disqualifier recorded in `registers/decisions/`.

## Step 2: Weighted criteria

Each criterion is scored 0–5 with a written justification and sources.

| Criterion | Provisional weight | What to assess |
|---|---|---|
| Focus fit | 20% | Buyer and product are on the focus list |
| Technical capability fit | 20% | Requirements match capabilities we or our suppliers can deliver |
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

- Record bid/no-bid decisions and win/loss outcomes in `registers/decisions/`.
- Periodically compare outcomes with original scores; propose weight changes to the owner.
- Change weights only with owner approval, and increment the rubric version.

## Output fields

`fit_score`, `rubric_version`, per-criterion `score` + `justification` + `sources`, `confidence`, `focus_status`, `evaluator_checked` (true/false).
