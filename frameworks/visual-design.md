# Framework: Visual Design and Diagrams

version: 1.0

On-demand framework for diagrams, posters, and charts. It is **not** loaded at cold-start boot. Diagrams live in `diagrams/` (index: `diagrams/README.md`). Policies stay authoritative; a visual explains them and never replaces them.

## 1. Four information-design principles

### 1.1 Tufte's information design

- **High data-ink ratio:** remove decoration that carries no information (no 3D effects, heavy borders, gradients, or chart junk). Every line, box, and label must earn its place.
- **Small multiples:** compare like with like by repeating one small panel in a `2×3` or `2×4` grid with the same scale and layout, instead of one crowded chart.
- **Micro/macro reading:** the whole picture is readable at a glance (macro), and each part stays legible when read closely (micro), for example a lifecycle arrow plus the status values on each node.

### 1.2 Gestalt principles

- **Enclosure:** a box or panel groups things that belong together (for example one ontology, one layer).
- **Proximity:** related items sit close together; unrelated items are separated by space, not by extra lines.
- **Figure-ground:** the main subject stands out from a quiet neutral ground; supporting context recedes.
- **Semantic color:** color encodes meaning and is never decoration. One meaning keeps one color across all visuals (see tokens in section 2.2).

### 1.3 C4 and explicit `In:` / `Out:` interface contracts

- Show architecture as layers or levels of zoom (context, then containers, then components), and stop at the level the audience needs.
- Every architecture box declares what enters (`In:`) and what leaves (`Out:`), so a reader can see each interface without reading code.
- Every diagram carries a clear legend for shapes, line styles, and colors.

### 1.4 Cognitive load and 4-tier progressive disclosure

Each poster or overview visual is read top to bottom in four tiers:

| Tier | Content | Job |
|---|---|---|
| Tier 1 | Kicker + headline + one-line thesis | Say what this is and why it matters in seconds |
| Tier 2 | Core diagram or grid | Show the structure |
| Tier 3 | Structured attribute or comparison strip | Give the details a reader compares |
| Tier 4 | Litmus test or action footer | Tell the reader how to check or what to do next |

Do not push Tier 3 detail into Tier 1, and do not hide the Tier 4 test in a footnote.

## 2. Three-tier text-as-code visual toolchain

All visuals are plain text in Git, so they can be reviewed in pull requests and diffed line by line.

| Tier | Location | Format | Use for |
|---|---|---|---|
| Flows | `diagrams/flows/*.md` | Mermaid | Lifecycles, sequence flows, and directed graphs; renders natively in GitHub |
| Posters | `diagrams/posters/*.html` | Self-contained editorial HTML/SVG | Explanatory one-page overviews; Git-diffable and ready to export to PNG, PDF, or SVG |
| Charts | `diagrams/charts/*.vl.json` | Vega-Lite v5 declarative JSON | Quantitative telemetry and forecasting |

### 2.1 Mermaid flows

- Keep one flow per file, with a short explanation under the diagram and a legend when line styles differ.
- Use labels that match repository terms and statuses exactly (for example `pre_solicitation`, `DEC-*`).

### 2.2 Poster design tokens

| Token | Value | Meaning |
|---|---|---|
| Neutral ground | `#F4F2EC` | Page background (figure-ground) |
| Charcoal spine | `#1A1A1A` | Structure, headings, the central operations layer |
| Primary AI / focus accent | `#B4532A` | AI agents, focus, the highlighted subject |
| Structure accent | `#0F766E` | Ontology objects, structure, stable systems |
| Alert / anomaly accent | `#D97706` | Alerts, anomalies, exceptions |

- Posters have zero dependencies: no external fonts, scripts, stylesheets, or images. Use system font stacks.
- Define tokens once as CSS custom properties at the top of each poster.

### 2.3 Vega-Lite charts

- Declare `"$schema": "https://vega.github.io/schema/vega-lite/v5.json"`.
- Label example or placeholder data clearly in the title, description, or metadata so nobody reads it as real telemetry.
- Use semantic colors from section 2.2 where a series carries meaning.

## 3. Traceability metadata (required for every visual)

Every visual declares these four fields so visuals never silently drift from schemas or policies:

| Field | Meaning |
|---|---|
| `purpose` | The question the visual answers |
| `audience` | Who reads it (for example owner, agents, reviewers) |
| `source_files` | The repository files the visual is drawn from |
| `last_verified` | The date (YYYY-MM-DD) the visual was last checked against those sources |

- Markdown flows use YAML frontmatter. HTML posters use `<meta name="purpose">`, `<meta name="audience">`, `<meta name="source_files">`, and `<meta name="last_verified">`. JSON charts use a top-level `"metadata"` object, which Vega-Lite ignores when rendering.
- When a listed source file changes, re-check the visual and update `last_verified`.
- Visuals are domain-neutral and multi-company: use canonical ID patterns and generic examples, never real confidential data.
