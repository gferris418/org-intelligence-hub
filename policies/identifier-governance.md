# Policy: Universal identifier governance (PHA-71)

Owner approved additive universal serial identifiers on 2026-12-25. The hub uses the format OIH-0000000001-OWN-BD-ACCESS-ASIA: namespace, globally unique ten-digit serial, controlled type, frozen scope and frozen mnemonic. The full UID and serial are immutable. Existing canonical IDs and native platform identifiers remain authoritative for their existing uses; no re-keying or mass renames. A UID grants no access or approval.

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
