---
purpose: "Map bitemporal forecasting and the unsupervised analytics modules, with their current status."
audience: "Owner, AI assistants, and reviewers"
source_files:
  - knowledge/patterns/README.md
  - policies/forecasting-and-calibration.md
  - frameworks/retrieval-protocol.md
  - db/neon-schema.sql
last_verified: 2026-12-24
---

# Intelligence patterns: bitemporal forecasting and unsupervised analytics

```mermaid
flowchart TB
    subgraph BT["Bitemporal history and forecasting"]
        PAST["Past<br/>temporal_events + indicators<br/>(valid time vs recorded time)"] --> PRESENT["Present<br/>live-state views"]
        PRESENT --> FUTURE["Future<br/>FCST-* forecasts"]
        FUTURE --> CAL["Calibration<br/>error + factor drift"]
        CAL -. "shadow-tested proposals" .-> PAST
    end

    subgraph UM["Unsupervised analytics (deferred until Neon has enough history)"]
        DB["DBSCAN<br/>demand hotspots"]
        HC["Hierarchical clustering<br/>taxonomy discovery"]
        IF["Isolation Forest<br/>outlier bid / price / deadline anomalies"]
        KM["K-Means<br/>buyer / supplier segmentation"]
        PCA["PCA<br/>composite multi-factor indices"]
        AE["Autoencoders<br/>explicitly deferred"]
    end

    CAL --> UM
    DB -. "candidate signals for review" .-> FUTURE
    IF -. "anomaly alerts for review" .-> FUTURE
```

## Status

| Module | Purpose | Status |
|---|---|---|
| DBSCAN | Demand hotspots | Deferred quantitative module; start with rolling SQL mention spikes |
| Hierarchical clustering | Taxonomy discovery | Deferred quantitative module; start with registry tagging and review |
| Isolation Forest | Outlier bid, price, and deadline anomalies | Deferred quantitative module; start with SQL median/threshold rules |
| K-Means | Buyer/supplier segmentation | Deferred quantitative module |
| PCA | Composite multi-factor indices | Deferred quantitative module; scoring keeps the explicit weighted rubric |
| Autoencoders | High-volume continuous signals | Explicitly deferred |

Details and adoption triggers: `knowledge/patterns/README.md`.

## Legend

- Solid arrows: data or process flow.
- Dashed arrows: feedback or signals proposed for human review.
