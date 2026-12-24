# Diagrams

On-demand visual index. Nothing in `diagrams/` is loaded at cold-start boot. Design rules: `frameworks/visual-design.md`.

## Index

| Visual | Tier / format | What it shows | Sources |
|---|---|---|---|
| [`diagrams/flows/opportunity-lifecycle.md`](flows/opportunity-lifecycle.md) | Mermaid flow | 360° commercial lifecycle: `signal` → `hypothesis` → `pre_solicitation` → `intake` → `score` → `DEC-*` → `PRJ-*` → `AWD-*` / `LL-*` / `FCST-*` calibration | Opportunity, decision, project, and forecast registers |
| [`diagrams/flows/intelligence-patterns.md`](flows/intelligence-patterns.md) | Mermaid flow | Bitemporal forecasting and the unsupervised analytics modules (DBSCAN, hierarchical clustering, Isolation Forest, K-Means, PCA; autoencoders deferred) | `knowledge/patterns/README.md`, `policies/forecasting-and-calibration.md` |
| [`diagrams/posters/two-ontologies.html`](posters/two-ontologies.html) | Editorial HTML poster | Business Ontology (`registry/`) vs Decision Ontology (`registers/decisions/`), canonical IDs, and the test for any agent | `policies/master-entity-registry.md`, `registers/decisions/README.md` |
| [`diagrams/posters/operations-layer.html`](posters/operations-layer.html) | Editorial HTML poster | "No Direct Line to Production" Operations Layer, satellite systems with `In:`/`Out:` contracts, and where to start | `policies/agent-operations.md`, `catalog/integration-blueprint.md` |
| [`diagrams/charts/forecast-calibration.vl.json`](charts/forecast-calibration.vl.json) | Vega-Lite v5 chart | Forecast calibration / win-rate telemetry template with labeled example data | `policies/forecasting-and-calibration.md`, `telemetry/schema.json` |
| [`diagrams/posters/workforce-performance-dashboard.html`](posters/workforce-performance-dashboard.html) | Editorial HTML dashboard | Workforce, agent, and swarm performance: KPI strip, actor type and execution mode comparison, department and project health, eval and calibration trends (example data) | `frameworks/workforce-evaluation.md`, `policies/human-ai-orchestration.md` |
| [`diagrams/charts/actor-performance.vl.json`](charts/actor-performance.vl.json) | Vega-Lite v5 chart | Performance across actor types and execution modes (example data) | `frameworks/workforce-evaluation.md` |
| [`catalog/integration-blueprint.md`](../catalog/integration-blueprint.md) | Mermaid topology (in catalog) | Three-layer stack topology: agent-to-platform and platform-to-platform edges | `catalog/platform-integrations.yaml` |

## Traceability

Every visual declares `purpose`, `audience`, `source_files`, and `last_verified`: YAML frontmatter in Markdown flows, `<meta>` tags in HTML posters, and a top-level `metadata` object in Vega-Lite JSON. When a source file changes, re-check the visual and update `last_verified`.

## Rendering and export

- **Mermaid:** GitHub renders ```mermaid fences in Markdown natively. For local export use the Mermaid CLI (`mmdc`) to produce SVG or PNG.
- **HTML posters:** open the file in any browser; no network or dependencies are needed. Export with the browser's Print → Save as PDF, or capture a PNG/SVG screenshot. Posters use the shared tokens: ground `#F4F2EC`, charcoal `#1A1A1A`, AI/focus `#B4532A`, structure `#0F766E`, alert `#D97706`.
- **Vega-Lite:** render a `.vl.json` spec with the Vega Editor (https://vega.github.io/editor/) or `vl2svg` / `vl2png` from `vega-cli`, then export SVG or PNG.
- Exported images are generated artifacts; keep the text source as the record in Git.
