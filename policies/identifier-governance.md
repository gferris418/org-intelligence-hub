# Policy: Universal identifier governance (PHA-71)

Owner approved additive universal serial identifiers on 2026-12-25. The hub uses the format OIH-0000000001-OWN-BD-ACCESS-ASIA: namespace, globally unique ten-digit serial, controlled type, frozen scope and frozen mnemonic. The full UID and serial are immutable. Existing canonical IDs and native platform identifiers remain authoritative for their existing uses; no re-keying or mass renames. A UID grants no access or approval.

## Architectural decision: why additive rather than replacement

**Status:** Accepted by owner on 2026-12-25. Initial implementation merged in PR #43 (a168595); related follow-up PHA-72.

The hub needs one durable, globally unique serial identity across logical business objects and physical repository assets, while existing canonical IDs, filenames, platform IDs and database keys already participate in working contracts.

| Alternative | Assessment |
|---|---|
| Replace all native IDs and rename paths | Simpler single identifier format, but breaks or requires migrating foreign keys, existing links, skill conventions, integrations, history and external references. Unnecessary migration risk. |
| Retain only the existing fragmented IDs | Lowest immediate effort, but no uniform way to discover and relate heterogeneous objects, detect cross-catalog identity collisions or inventory every managed asset. |
| Add a universal UID and explicit crosswalk | Chosen: stable serial identity, compatibility, incremental onboarding, portable discovery and knowledge-graph joins without changing source authority. |

The universal identifier is the durable joining and discovery key; native identifiers remain valid in their own authority boundaries. A logical resource and its file/folder representations are separate managed objects with explicit links. One organization's multiple business roles must not become duplicate organizational identities.

**Consequences:** the crosswalk, source selectors and lifetime allocation ledger require stewardship, reconciliation, review and CI. UID uniqueness alone does not prove entity equivalence, permissions, current business status or provenance. Frozen mnemonic/scope segments are hints at allocation time, not current classification. Resolve sensitive records only through authorized sources. Preserve all old UIDs verbatim even when a formatting convention improves; for newly allocated OWN, BUY, SUP and PRD records, omit an already-represented exact legacy type-and-scope prefix from the mnemonic (e.g. OWN-BD-EXAMPLE becomes a suffix of EXAMPLE). This is a forward-only allocator convention, not a mandate to edit historical IDs.

Reconsider only when a demonstrated interoperability, scalability or integrity requirement cannot be met by additive aliases/adapters. Any alternative migration requires an explicit owner-approved decision, dependency impact analysis, compatibility and recovery tests, and a staged rollback plan. No automatic re-keying, source-of-truth consolidation or broad permissions follow from this decision.

## Scope and authority

The Git ledger `registry/identifiers.json` is authoritative for universal allocations; `catalog/identifier-types.yaml` defines the type codes, scope codes and discovery rules. Business facts remain in their existing authoritative registries. Each tracked file and implied folder (including root) receives a separate identifier. A managed logical object has a distinct UID even if declared in a file with its own UID. Git does not track empty directories; ignored files and Git internals are excluded.

## Lifecycle

- Never reuse a serial, including after rejection, retirement or supersession. Retain all allocations. Allocate above the largest prior serial.
- A rename or move preserves the UID; record the old locator in previous_locators and update the current structural parent. A different copy or replacement gets a new UID. Retire removed identities explicitly. Do not resolve a historical path as a current path.
- Resolve native IDs through aliases, not fuzzy guesses. One organization can have multiple commercial roles without multiple organization identities. Ambiguous identity or cross-catalog equivalence needs owner review.
- The ledger contains source locators and structural parents, not duplicated business payloads. Never add secret values, personal details or confidential bodies.
- Review all proposals on a feature branch and obtain owner approval before merge. Concurrent branches can propose the same serial; rebase and validate against current main before merge. GitHub Free does not enforce a merge queue.
- CI must reject missing/stale active locators, duplicate serials/aliases, invalid parents, unknown codes and changes or reuse of prior allocations. New external adapters require reviewed coverage and privacy rules.
- Initial enforcement covers Git paths and the explicitly declared registry/catalog collections, skills, personas, selected logical artifacts and SQL definitions. Unkeyed nested records and externally held objects are not claimed covered until independently inventoried.

PHA-70 production deployment remains separately gated. No production SQL, file moves, connector permission changes or data migration are authorized here.

## Stable nested and business-register identity (PHA-73)

Outcome workflow steps carry an explicit immutable `step_id` scoped to their route; `step` is order only. Change order or action wording without changing identity; a materially different step is a new allocation after retiring the old one. Resolve using `outcome-step:<route_id>:<step_id>`. The route UID is the structural parent; `component_id` refers to an existing managed component and does not mint another component.

Opportunity, decision and forecast Markdown records and canonically named LL reviews under registers/ resolve by validated frontmatter ID and filename. A project master row and its required plan.md represent one project identity; the plan has its own physical file UID and the project can be resolved with `project-plan:<PRJ-ID>`. Missing, mismatched or orphaned project plans fail validation. No new business records are authorized by discovery or allocation.

This slice covers explicit outcome steps and the existing register conventions. Nested lots, evidence items, external resources and other independently managed subobjects need reviewed stable keys and coverage before claiming full inventory. Do not turn arbitrary attributes, references, list positions or secret pointers into separate identities.

## PHA-85 — contextual identity boundary

Historical BUY/SUP/OWN type segments remain frozen compatibility metadata, not present roles or permanent organization kinds. Do not allocate a second identity for a changed role, or merge units by shared function/name. Future neutral identity type codes and migration rules require reviewed additive proposals; no rekeying. See master-entity-registry section 0 for contextual assignments and the executable synthetic pilot.
