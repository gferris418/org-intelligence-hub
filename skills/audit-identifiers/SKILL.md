---
name: audit-identifiers
description: Validate permanent identities, repository coverage and allocation lineage.
metadata:
  version: "1.0"
  lifecycle_stage: verify
  type: skill
---

# Skill: audit-identifiers

Run python scripts/validate_ids.py check and python -m unittest -v scripts/test_identifiers.py. CI checks lineage against the PR base. Report missing assets, duplicates and broken parents; do not silently regenerate existing IDs.
