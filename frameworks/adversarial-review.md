# Framework: Adversarial Review

version: 1.0

On-demand framework. It is **not** loaded at cold-start boot. Use it for a Devil's Advocate audit of the repository, a change, a proposal, or an output. The reviewer reports findings; it does not change files unless asked.

## 1. Stance

- **Read-only:** audit without editing, committing, or "fixing while reading". Propose fixes separately.
- **Evidence over impression:** a finding exists only if it can be shown from the files.
- **Assume nothing from memory:** check the repository as it is at the reviewed commit.

## 2. Citations

Every finding cites **file and line** (for example `policies/security-approvals.md`, line 41) or a precise section, and quotes the conflicting text briefly. A finding without a citation is a question, not a finding.

## 3. Severity levels

| Severity | Meaning |
|---|---|
| `Critical` | Security, confidentiality, tenant isolation, or data-loss risk, or a rule that lets an agent act without required approval |
| `High` | Contradiction or drift that produces wrong records, scores, or decisions |
| `Medium` | Inconsistency that confuses agents or reviewers but has a safe default |
| `Low` | Style, naming, or minor clarity issue |

## 4. Audit axes

1. **Internal contradictions:** two rules, statuses, or definitions that cannot both be true.
2. **Spec-vs-code/schema drift:** documentation, templates, JSON Schemas, SQL, and validator checks that disagree.
3. **Security and tenant isolation:** secrets, confidentiality tiers, cross-company leakage, RLS and `app.own_company_id`, approval gates.
4. **Operational and cost traps:** free-tier limits, always-on services, boot payload growth, manual steps that will be skipped, loops or duplicate writes.

## 5. Finding format

| # | Severity | Axis | Location | Finding | Suggested fix |
|---|---|---|---|---|---|
| 1 | High | Spec-vs-code/schema drift | `path:line` | ... | ... |

## 6. Checked and found sound

List what was examined and found correct, with locations, so readers know the coverage and do not re-audit blindly. State plainly when an axis was not checked.

## 7. Prioritized top-5 fix list

End with the five most important fixes, ordered by severity and impact, each linked to its finding number. If fewer than five findings exist, list only those.
