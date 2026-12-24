---
purpose: "Show the 360-degree commercial lifecycle from early signal to award, lessons learned, and forecast calibration."
audience: "Owner, AI assistants, and reviewers"
source_files:
  - registers/opportunities/README.md
  - templates/opportunity.md
  - registers/decisions/README.md
  - registers/projects/README.md
  - registers/forecasts/README.md
  - policies/forecasting-and-calibration.md
last_verified: 2026-12-24
---

# Opportunity lifecycle (360°)

```mermaid
flowchart LR
    S["signal"] --> H["hypothesis"] --> P["pre_solicitation"] --> I["intake"] --> SC["score"]
    SC --> D{"DEC-*<br/>bid / no_bid / pursue / drop"}
    D -- "bid or pursue" --> SUB["submitted"]
    D -- "no_bid or drop" --> END1["closed: no_bid / dropped"]
    SUB --> OUT{"outcome"}
    OUT -- "won" --> PRJ["PRJ-*<br/>delivery project"]
    OUT -- "lost / cancelled" --> LL
    PRJ --> AWD["AWD-*<br/>award and post-award"]
    AWD --> LL["LL-*<br/>lessons learned"]
    END1 --> LL
    LL --> FCST["FCST-*<br/>calibration"]
    FCST -. "recalibrated factors" .-> SC
```

## Reading the diagram

- Statuses `signal`, `hypothesis`, `pre_solicitation`, `intake`, `submitted`, `won`, `lost`, `no_bid`, and `cancelled` come from the opportunity status list in `templates/opportunity.md`.
- `score` applies `policies/scoring-rubric.md`; the bid or no-bid choice is recorded as a `DEC-*` decision (`registers/decisions/README.md`).
- A win creates a delivery project `PRJ-*`. The award and post-award record is `AWD-*`.
- Lessons learned (`LL-*`) feed forecast calibration (`FCST-*`), which updates the factors used at scoring.

## Legend

- Solid arrows: normal lifecycle progression.
- Dashed arrow: feedback from calibration to scoring.
- Diamond: decision or outcome branch.
