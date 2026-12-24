# Security remediation (proposed; not deployed)

## Single-owner operating model

The Managing Director is the sole authorized human user and final approver across all operating companies. Company IDs represent business and legal boundaries, not separate human accounts. The owner may request consolidated or company-specific views, subject to contractual and legal restrictions. Agents, connectors and automations are non-human service principals with separate, least-privilege credentials; they must never impersonate the owner or inherit unrestricted access. Shared buyer, supplier and product reference intelligence may be reused when classification and contractual restrictions permit. Confidential pricing, banking, tender and contract records retain company attribution and storage controls. Owner access must be authenticated and audited; a prompt, company selector or client-set variable is not proof of authority. External actions, payments, destructive operations and production changes retain explicit owner approval gates. No additional human accounts are authorized.

Frameworks: NIST CSF 2.0, AI RMF, STRIDE, OWASP ASVS and LLM security guidance, least privilege, TDD and SRE. These are design references, not certification claims.

## Deployment gates
- AUD-001: v14 fresh schema binds tenant scope to authenticated session_user via an administrator-managed mapping. No client-set administrative override. Use dedicated non-owner, non-BYPASSRLS login roles, no role escalation, no shared login pool across companies. Unmapped logins fail closed; shared and multi-company records are denied for scoped service logins; authenticated owner-wide access requires a separately tested provisioning mechanism.
- AUD-002: deny application grants to unclassified tables until a table/column access matrix and tenant-aware foreign keys are reviewed. Verify actual grants and ownership.
- AUD-003: owner must enable enforceable branch protection or restrict write credentials; no production launch without verification.
- AUD-004: CI regression checks identity mapping; add real two-company fixtures and SELECT/INSERT/UPDATE/DELETE tests before deployment.
- AUD-005/006: repository v14 is proposed; deployed v13 is reported, not independently verified.
- AUD-007: Git-to-Neon worker must use revision checkpoints, idempotency, reconciliation and retry/dead-letter handling.
- AUD-008: approval gateway must bind authenticated approver, tenant, action, payload digest, expiry and single-use execution key; deny by default.
- AUD-009: run seeded agent scenarios with isolated fixtures and no real external side effects.
- AUD-010: M365 is authority for confidential originals; derived data inherits classification. No confidential replica until scope and retention are approved.
- AUD-011/012: full-history secret scan, immutable CI dependencies and dependency integrity verification remain open.

## Rollout
Do not rerun the fresh schema against production. Prepare a reviewed transactional v13-to-v14 migration, backup and restore rehearsal, role inventory, staged login mapping, and behavioral tests on a disposable database. Verify no owner or BYPASSRLS credentials are available to agents. Roll back by disabling application access and restoring the approved backup if isolation fails; do not restore the mutable-GUC authorization mechanism.

Threats: spoofed tenant identity, unauthorized policy edits, cross-tenant joins, prompt injection, replayed approvals, stale synchronization, confidential derived data leakage. Each gate needs independent evidence before closure.
