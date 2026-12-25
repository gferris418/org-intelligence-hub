# Security Policy

`org-intelligence-hub` is a private policy and context hub owned by [@gferris418](https://github.com/gferris418). This document is the repository security reporting and vulnerability-handling policy.

## Supported versions

Security updates are applied on the default branch only.

| Branch | Supported |
| --- | --- |
| `main` | Yes |
| Other branches, tags, or forks | No |

## Reporting a vulnerability

Do not open a public GitHub issue, pull request, or discussion that contains vulnerability details, exploit steps, credentials, or private data.

Report privately by contacting the repository owner, [@gferris418](https://github.com/gferris418), through GitHub. If GitHub private vulnerability reporting or a draft security advisory is available to you on this repository, use that path. This private repository does not publish a security email address.

Include:

- A short summary of the issue and the affected files, workflow, or commit if known
- The impact you observed
- Reproduction notes that do not require sharing live secrets

The owner reviews reports and decides handling. Do not expect a public advisory for this private repository.

## What to report

Report suspected vulnerabilities and security-control failures, including:

- Secrets, tokens, passwords, or connection strings committed to Git or CI logs
- Unauthorized access paths, broken approval boundaries, or tenant-isolation failures
- Supply-chain issues in CI images, pinned dependencies, or validation tooling
- Accidental exposure of confidential repository content

## Handling

1. Keep the report private. Do not copy secrets or confidential bodies into issues, pull requests, `state/current.md`, `state/handoff-log.md`, or chat.
2. If a secret is found, stop, do not repeat the value, tell the owner, and rotate the credential. See [`policies/security-approvals.md`](policies/security-approvals.md).
3. Fixes land through a branch and pull request into `main`. Agents draft and propose; the owner approves merges and any production or credential change.
4. Remaining audit gates and live-versus-repository evidence stay recorded in [`db/security-remediation.md`](db/security-remediation.md).

## Repository controls

- No raw secrets in Git. Use credential pointers such as `env:DB_PRIMARY_URL`.
- Working-tree secret patterns are checked by `scripts/validate.py`.
- Full Git history is scanned in CircleCI with a pinned, checksum-verified Gitleaks release.
- CircleCI installs hash-pinned Python dependencies and digest-pinned Docker images, and runs `pip-audit` with CycloneDX SBOM generation.

These controls reduce risk. They are not a certification claim.
