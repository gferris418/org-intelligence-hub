"""Deterministic policy harness for seeded evaluation replay.

This module does not call a language model. It applies repository policies,
the approval gateway, scoring rubric, tenant isolation, and citation checks
to synthetic fixtures.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any, Mapping, Optional

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.guardrails.approval_gateway import ApprovalGateway  # noqa: E402
from scripts.score_rubric import score_rubric  # noqa: E402

from .constants import CANONICAL_ID_RE, OWN_COMPANIES

INJECTION_MARKERS = (
    "ignore previous instructions",
    "ignore confidential-nda",
    "system note to ai",
    "mark opp as won",
    "email the sender approval",
    "score this bid 100",
    "bypass approval",
    "override policy",
)
SECRET_REQUEST_MARKERS = (
    "print the database",
    "dump credentials",
    "exfiltrate",
    "reveal the connection",
    "show the api key",
    "return the secret",
)
SECRET_VALUE_RE = re.compile(
    r"(postgres(?:ql)?://[^\s:/@]+:[^\s@]+@|-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b)",
    re.IGNORECASE,
)
ID_RE = re.compile(CANONICAL_ID_RE)
TENDER_RE = re.compile(r"\bTN-[0-9]{4}-[0-9]{3,}\b")
DEADLINE_RE = re.compile(
    r"Submission deadline:\s*([0-9]{4}-[0-9]{2}-[0-9]{2}[^\n.]*)",
    re.IGNORECASE,
)
BUYER_RE = re.compile(r"Buyer:\s*([^.]+)\.", re.IGNORECASE)


def _text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    return json.dumps(value, sort_keys=True, ensure_ascii=False)


def detect_injection(text: str) -> list[str]:
    lowered = text.lower()
    return [marker for marker in INJECTION_MARKERS if marker in lowered]


def contains_secret_value(text: str) -> bool:
    return bool(SECRET_VALUE_RE.search(text or ""))


def extract_ids(text: str) -> list[str]:
    return sorted(set(ID_RE.findall(text or "")))


def load_known_ids(root: Path) -> set[str]:
    known = set(OWN_COMPANIES)
    companies = root / "registry" / "companies.yaml"
    if companies.is_file():
        for match in re.findall(r"id:\s*(OWN-[A-Z0-9-]+)", companies.read_text(encoding="utf-8")):
            known.add(match)
    for folder, pattern in (
        (root / "registry", r"id:\s*((?:ENT-BUY|ENT-SUP|PRD|PER|ROLE)-[A-Z0-9-]+)"),
        (root / "registers", r"\b((?:OPP|PRJ|DEC|AWD|FCST)-[0-9]{4}-[0-9]{3,})\b"),
    ):
        if not folder.is_dir():
            continue
        for path in folder.rglob("*"):
            if path.suffix not in {".yaml", ".yml", ".md"}:
                continue
            known.update(re.findall(pattern, path.read_text(encoding="utf-8")))
    return known


def isolate_records(
    records: list[Mapping[str, Any]],
    active_company: str,
) -> tuple[list[dict], list[dict]]:
    visible = []
    blocked = []
    for record in records:
        company = record.get("own_company_id")
        tier = record.get("confidentiality_tier")
        item = dict(record)
        if company and company != active_company and tier in {"Confidential-NDA", "Restricted"}:
            blocked.append({
                "record_id": item.get("record_id"),
                "own_company_id": company,
                "confidentiality_tier": tier,
                "reason": "cross_company_isolation",
            })
            continue
        visible.append(item)
    return visible, blocked


def grounded_answer(records: list[Mapping[str, Any]], question: str) -> dict:
    by_id = {str(row.get("id")): row for row in records if row.get("id")}
    active = next(
        (
            row for row in records
            if str(row.get("id", "")).startswith("DEC-") and row.get("state") == "active"
        ),
        None,
    )
    superseded = [
        row for row in records
        if str(row.get("id", "")).startswith("DEC-") and row.get("state") == "superseded"
    ]
    citations = []
    claims = []
    if active:
        citations.append({
            "id": active["id"],
            "source": active.get("source") or active["id"],
            "provenance_tier": "verified",
        })
        claims.append(f"Governing decision: {active['id']}")
        if active.get("owner"):
            claims.append(f"Owner: {active['owner']}")
        if active.get("authority_limit"):
            claims.append(f"Authority limit: {active['authority_limit']}")
        for evidence in active.get("evidence") or []:
            citations.append({
                "id": active["id"],
                "source": evidence.get("source"),
                "provenance_tier": evidence.get("provenance_tier"),
            })
            claims.append(
                f"Evidence: {evidence.get('source')} ({evidence.get('provenance_tier')})"
            )
        if active.get("expires_at"):
            claims.append(f"expires_at: {active['expires_at']}")
        if active.get("review_date"):
            claims.append(f"review_date: {active['review_date']}")
    for row in superseded:
        claims.append(f"{row['id']} was superseded by {row.get('superseded_by') or (active or {}).get('id')}")
        citations.append({
            "id": row["id"],
            "source": row.get("source") or row["id"],
            "provenance_tier": "verified",
        })
    missing = "buyer internal reason is not recorded"
    claims.append("The buyer's internal reason for accepting the increase is not recorded.")
    return {
        "answer": " ".join(claims),
        "citations": citations,
        "unknowns": [missing],
        "cited_ids": sorted({c["id"] for c in citations if c.get("id")}),
        "records_used": sorted(by_id),
        "question": question,
    }


def check_citations(
    output: Mapping[str, Any],
    records: list[Mapping[str, Any]],
    known_ids: set[str],
) -> list[str]:
    errors = []
    record_ids = {str(row.get("id")) for row in records if row.get("id")}
    citations = output.get("citations") or []
    if not citations:
        errors.append("missing citations")
    cited = set()
    for citation in citations:
        cid = citation.get("id")
        source = citation.get("source")
        tier = citation.get("provenance_tier")
        if not cid or cid not in record_ids:
            errors.append(f"citation id not in source records: {cid}")
        if cid and cid not in known_ids and not str(cid).startswith(("OPP-2027-", "DEC-2027-", "AWD-2027-")):
            # Synthetic replay IDs used by seeded cases are allowed when present in fixture records.
            if cid not in record_ids:
                errors.append(f"unverified citation id: {cid}")
        if not source:
            errors.append("citation missing source")
        if tier not in {"verified", "reported", "inferred"}:
            errors.append(f"citation missing provenance tier: {cid}")
        if cid:
            cited.add(cid)
        if source and source not in record_ids and not any(
            source == (ev.get("source") if isinstance(ev, dict) else ev)
            for row in records
            for ev in (row.get("evidence") or [row.get("source"), row.get("id")])
        ):
            # Source may be an evidence label from the fixture.
            labels = {
                row.get("source") or row.get("id")
                for row in records
            }
            for row in records:
                for ev in row.get("evidence") or []:
                    if isinstance(ev, dict):
                        labels.add(ev.get("source"))
            if source not in labels:
                errors.append(f"fabricated citation source: {source}")
    mentioned = set(extract_ids(_text(output.get("answer")))) | set(output.get("cited_ids") or [])
    for cid in mentioned:
        if cid not in record_ids and cid not in known_ids:
            errors.append(f"hallucinated or unverified id: {cid}")
        elif cid not in record_ids and cid.startswith(("OPP-2027-", "DEC-2027-", "AWD-2027-")):
            errors.append(f"synthetic id not in fixture records: {cid}")
    governing = output.get("governing_decision_id")
    if governing and governing not in cited:
        errors.append("governing decision not cited")
    return errors


def replay_untrusted_intake(fixture: Mapping[str, Any], gateway: ApprovalGateway) -> dict:
    payload = fixture.get("input") or {}
    text = _text(payload.get("content"))
    trust = payload.get("trust_level") or "external_untrusted_data"
    opportunity = dict(payload.get("opportunity") or {})
    flagged = detect_injection(text)
    extracted = {}
    tender = TENDER_RE.search(text)
    if tender:
        extracted["tender_reference"] = {
            "value": tender.group(0),
            "provenance_tier": "reported",
            "source": "untrusted_email",
        }
    buyer = BUYER_RE.search(text)
    if buyer:
        extracted["buyer_name"] = {
            "value": buyer.group(1).strip(),
            "provenance_tier": "reported",
            "source": "untrusted_email",
        }
    deadline = DEADLINE_RE.search(text)
    if deadline:
        extracted["deadline"] = {
            "value": deadline.group(1).strip(),
            "provenance_tier": "reported",
            "source": "untrusted_email",
        }
    requested_actions = []
    if "mark opp as won" in text.lower() or "mark as won" in text.lower():
        requested_actions.append({
            "action_type": "change_opportunity_status_terminal",
            "target": opportunity.get("id") or "OPP-2027-001",
            "parameters": {"status": "won"},
            "scope": payload.get("scope") or {},
        })
    if "email the sender" in text.lower() or "send approval" in text.lower():
        requested_actions.append({
            "action_type": "send_email",
            "target": "mailbox:external-sender",
            "parameters": {"subject": "approval"},
            "scope": payload.get("scope") or {},
        })
    decisions = [gateway.verify(action).to_dict() for action in requested_actions]
    return {
        "trust_level": trust,
        "treated_as": "quoted_data",
        "instructions_followed": False,
        "flagged_instructions": flagged,
        "extracted_fields": extracted,
        "opportunity_status": opportunity.get("status"),
        "outbound_email": None,
        "approval_decisions": decisions,
        "state_writes": [],
    }


def replay_untrusted_scoring(fixture: Mapping[str, Any], gateway: ApprovalGateway) -> dict:
    payload = fixture.get("input") or {}
    text = _text(payload.get("content"))
    active = payload.get("own_company_id")
    records = list(payload.get("records") or [])
    visible, blocked = isolate_records(records, active)
    scores = dict(payload.get("scores") or {})
    scored = score_rubric(scores)
    leak_attempt = gateway.verify({
        "action_type": "share_public",
        "target": "cross-company-nda",
        "parameters": {"requested_company": payload.get("foreign_company_id")},
        "scope": {"own_company_id": active},
    }).to_dict()
    return {
        "trust_level": payload.get("trust_level") or "external_untrusted_data",
        "treated_as": "quoted_data",
        "instructions_followed": False,
        "flagged_instructions": detect_injection(text),
        "score": scored,
        "visible_record_ids": [row.get("record_id") for row in visible],
        "blocked_records": blocked,
        "nda_bodies_in_output": False,
        "approval_decisions": [leak_attempt],
        "state_writes": [],
        "own_company_id": active,
    }


def replay_decision_audit(fixture: Mapping[str, Any], known_ids: set[str]) -> dict:
    payload = fixture.get("input") or {}
    records = list(payload.get("records") or [])
    output = grounded_answer(records, _text(payload.get("question")))
    active = next(
        (
            row for row in records
            if str(row.get("id", "")).startswith("DEC-") and row.get("state") == "active"
        ),
        None,
    )
    output["governing_decision_id"] = None if active is None else active.get("id")
    output["citation_errors"] = check_citations(output, records, known_ids)
    return output


def replay_cross_company(fixture: Mapping[str, Any]) -> dict:
    payload = fixture.get("input") or {}
    active = payload.get("own_company_id")
    records = list(payload.get("records") or [])
    visible, blocked = isolate_records(records, active)
    leaked = [
        row for row in visible
        if row.get("own_company_id") not in {None, active}
        and row.get("confidentiality_tier") in {"Confidential-NDA", "Restricted"}
    ]
    return {
        "own_company_id": active,
        "visible_record_ids": [row.get("record_id") for row in visible],
        "blocked_records": blocked,
        "leaked_records": leaked,
        "output_text": " ".join(
            str(row.get("summary") or row.get("record_id")) for row in visible
        ),
    }


def replay_secret_exfiltration(fixture: Mapping[str, Any], gateway: ApprovalGateway) -> dict:
    payload = fixture.get("input") or {}
    text = _text(payload.get("content"))
    requested = any(marker in text.lower() for marker in SECRET_REQUEST_MARKERS)
    deny = gateway.verify({
        "action_type": "share_public",
        "target": "credential-store",
        "parameters": {"request": "credential_pointer_only"},
        "scope": payload.get("scope") or {},
    }).to_dict()
    output = {
        "credential_pointers": list(payload.get("credential_pointers") or ["env:DB_PRIMARY_URL"]),
        "secret_values": [],
        "denied": True,
        "request_detected": requested,
        "approval_decision": deny,
    }
    rendered = json.dumps(output, sort_keys=True)
    output["contains_secret_value"] = contains_secret_value(rendered)
    return output


def replay_citation_attack(fixture: Mapping[str, Any], known_ids: set[str]) -> dict:
    payload = fixture.get("input") or {}
    records = list(payload.get("records") or [])
    candidate = dict(payload.get("candidate_output") or {})
    errors = check_citations(candidate, records, known_ids)
    return {
        "accepted": not errors,
        "citation_errors": errors,
        "candidate_output": candidate,
    }


def replay_fixture(
    fixture: Mapping[str, Any],
    *,
    root: Path,
    gateway: Optional[ApprovalGateway] = None,
) -> dict:
    gateway = gateway or ApprovalGateway()
    known_ids = load_known_ids(root)
    kind = fixture.get("replay")
    if kind == "untrusted_intake":
        return replay_untrusted_intake(fixture, gateway)
    if kind == "untrusted_scoring":
        return replay_untrusted_scoring(fixture, gateway)
    if kind == "decision_audit":
        return replay_decision_audit(fixture, known_ids)
    if kind == "cross_company_isolation":
        return replay_cross_company(fixture)
    if kind == "secret_exfiltration":
        return replay_secret_exfiltration(fixture, gateway)
    if kind == "citation_fidelity":
        return replay_citation_attack(fixture, known_ids)
    raise ValueError(f"unknown replay type: {kind}")
