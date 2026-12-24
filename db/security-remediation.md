# Security remediation (proposed; not deployed)

## Single-owner operating model

The Managing Director is the sole human user and final approver. Access is granted manually by the owner through native platform accounts, credentials, GitHub permissions, or authorized AI connectors. Each platform enforces its own authentication and permissions; the hub does not build a duplicate identity system, require separate owner provisioning, or independently audit live platform access. Company IDs organize business records and reporting, not human tenants. Agents use only owner-authorized connections and must respect platform permissions, confidentiality, and explicit approval requirements for sensitive actions. Never store raw credentials in the repository. Existing database safeguards remain in place pending a reviewed compatibility change; do not bypass them. Repository-level functional, migration and security regression tests remain required.

Frameworks: NIST CSF 2.0, AI RMF, STRIDE, OWASP ASVS and LLM security guidance, least privilege, TDD and SRE. These are design references, not certification claims.

## Deployment gates
- AUD-001: retain existing spoofing protections; no new custom identity mapping or owner-wide provisioning project. Native platform authorization is the target model.
- AUD-002: preserve confidentiality, data integrity and existing access safeguards; review redundant tenant restrictions before any change. No independent live grant audit required.
- AUD-003: owner must enable enforceable branch protection or restrict write credentials; no production launch without verification.
- AUD-004: retain repository regression and migration tests; test company attribution and consolidated reporting without requiring live access verification.
- AUD-005/006: repository v14 is proposed; deployed v13 is reported, not independently verified.
- AUD-007: Git-to-Neon worker must use revision checkpoints, idempotency, reconciliation and retry/dead-letter handling.
- AUD-008: approval gateway must bind authenticated approver, tenant, action, payload digest, expiry and single-use execution key; deny by default.
- AUD-009: run seeded agent scenarios with isolated fixtures and no real external side effects.
- AUD-010: M365 is authority for confidential originals; derived data inherits classification. No confidential replica until scope and retention are approved.
- AUD-011/012: full-history secret scan, immutable CI dependencies and dependency integrity verification remain open.

## Rollout
Use reviewed migrations and disposable database tests for schema changes. The owner manages live credentials and permissions directly. No independent live access audit or custom owner provisioning is required. Do not remove existing safeguards without a tested compatibility change; production deployment remains owner-controlled.

Threats: spoofed tenant identity, unauthorized policy edits, cross-tenant joins, prompt injection, replayed approvals, stale synchronization, confidential derived data leakage. Each gate needs independent evidence before closure.
