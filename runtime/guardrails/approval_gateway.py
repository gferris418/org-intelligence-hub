#!/usr/bin/env python3
"""Fail-closed approval gateway for sensitive actions (PHA-58 / AUD-008).

Converts policies/security-approvals.md into an execution-boundary check.
Native platform login remains the access boundary; this module does not
implement a custom identity system.

Stdlib only. Injectable clock, consumed-approval store, and audit log.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Optional

try:
    import fcntl
except ImportError:  # pragma: no cover - Windows fallback
    fcntl = None  # type: ignore


POLICY_RANK = {
    "automatic": 0,
    "owner_approval": 1,
    "always_human": 2,
}

AUTOMATIC_ACTIONS = frozenset({
    "read_repository",
    "read_authorized_source",
    "draft_content",
    "classify",
    "compute_score",
    "run_validation",
    "write_telemetry",
})

OWNER_APPROVAL_ACTIONS = frozenset({
    "change_registry_id",
    "activate_domain_pack",
    "create_opportunity",
    "create_project",
    "change_opportunity_status_terminal",
    "activate_decision",
    "create_linear_task",
    "change_subscription",
    "write_neon_production",
    "change_policy",
    "add_connector",
})

ALWAYS_HUMAN_ACTIONS = frozenset({
    "send_email",
    "send_message",
    "contact_counterparty",
    "submit_bid",
    "accept_terms",
    "publish",
    "share_public",
    "delete_record",
    "purchase",
    "payment",
    "subscription_signup",
})

SENSITIVE_KEY_RE = re.compile(
    r"(password|passwd|secret|token|api[_-]?key|access[_-]?token|"
    r"connection[_-]?string|authorization|credential|private[_-]?key)",
    re.IGNORECASE,
)
SECRET_VALUE_RE = re.compile(
    r"(postgres(?:ql)?://[^\s:/@]+:[^\s@]+@|-----BEGIN [A-Z ]*PRIVATE KEY-----)",
    re.IGNORECASE,
)
UTC_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|\+00:00)$"
)
UP_TO_RE = re.compile(r"^up_to:([0-9]+(?:\.[0-9]+)?):([A-Z]{3})$")
DIGEST_RE = re.compile(r"^[a-f0-9]{64}$")
SCOPE_KEYS = ("own_company_id", "country_code", "domain")
HUMAN_APPROVER_TYPES = frozenset({"human", "owner"})


class GatewayError(ValueError):
    """Raised for malformed gateway inputs that cannot be evaluated."""


@dataclass(frozen=True)
class Decision:
    allowed: bool
    decision: str
    denial_reason: Optional[str]
    action_digest: str
    approval_id: Optional[str]
    execution_outcome: str
    audit_record: Mapping[str, Any]

    def to_dict(self) -> dict:
        return {
            "allowed": self.allowed,
            "decision": self.decision,
            "denial_reason": self.denial_reason,
            "action_digest": self.action_digest,
            "approval_id": self.approval_id,
            "execution_outcome": self.execution_outcome,
        }


class SystemClock:
    def now(self) -> datetime:
        return datetime.now(timezone.utc)


class FrozenClock:
    def __init__(self, instant: datetime):
        if instant.tzinfo is None:
            raise GatewayError("clock instant must be timezone-aware UTC")
        self._instant = instant.astimezone(timezone.utc)

    def now(self) -> datetime:
        return self._instant


class MemoryConsumedStore:
    def __init__(self) -> None:
        self._consumed: set[str] = set()

    def is_consumed(self, approval_id: str) -> bool:
        return approval_id in self._consumed

    def consume(self, approval_id: str, action_digest: str) -> bool:
        """Return True if this call consumed the approval; False if already used."""
        if approval_id in self._consumed:
            return False
        self._consumed.add(approval_id)
        return True


class JsonlConsumedStore:
    """Append-only consumed-approval store with an exclusive file lock."""

    def __init__(self, path: os.PathLike | str):
        self.path = Path(path)

    def _load_ids(self) -> set[str]:
        if not self.path.exists():
            return set()
        ids = set()
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            approval_id = row.get("approval_id")
            if isinstance(approval_id, str) and approval_id:
                ids.add(approval_id)
        return ids

    def is_consumed(self, approval_id: str) -> bool:
        return approval_id in self._load_ids()

    def consume(self, approval_id: str, action_digest: str) -> bool:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a+", encoding="utf-8") as handle:
            _lock(handle)
            try:
                handle.seek(0)
                ids = set()
                for line in handle:
                    if not line.strip():
                        continue
                    row = json.loads(line)
                    existing = row.get("approval_id")
                    if isinstance(existing, str) and existing:
                        ids.add(existing)
                if approval_id in ids:
                    return False
                handle.seek(0, os.SEEK_END)
                handle.write(json.dumps({
                    "approval_id": approval_id,
                    "action_digest": action_digest,
                }, sort_keys=True, separators=(",", ":")) + "\n")
                handle.flush()
                os.fsync(handle.fileno())
                return True
            finally:
                _unlock(handle)


class MemoryAuditLog:
    def __init__(self) -> None:
        self.records: list[dict] = []
        self._prev = "0" * 64

    def append(self, record: Mapping[str, Any]) -> dict:
        sealed = _seal_audit_record(record, self._prev)
        self.records.append(sealed)
        self._prev = sealed["record_hash"]
        return sealed

    def verify_integrity(self) -> bool:
        return _verify_chain(self.records)


class JsonlAuditLog:
    def __init__(self, path: os.PathLike | str):
        self.path = Path(path)

    def _read(self) -> list[dict]:
        if not self.path.exists():
            return []
        records = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                records.append(json.loads(line))
        return records

    def append(self, record: Mapping[str, Any]) -> dict:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a+", encoding="utf-8") as handle:
            _lock(handle)
            try:
                handle.seek(0)
                prev = "0" * 64
                for line in handle:
                    if line.strip():
                        prev = json.loads(line).get("record_hash") or prev
                sealed = _seal_audit_record(record, prev)
                handle.seek(0, os.SEEK_END)
                handle.write(json.dumps(sealed, sort_keys=True, separators=(",", ":")) + "\n")
                handle.flush()
                os.fsync(handle.fileno())
                return sealed
            finally:
                _unlock(handle)

    def verify_integrity(self) -> bool:
        return _verify_chain(self._read())


def classify_action(action_type: str) -> Optional[str]:
    if action_type in AUTOMATIC_ACTIONS:
        return "automatic"
    if action_type in OWNER_APPROVAL_ACTIONS:
        return "owner_approval"
    if action_type in ALWAYS_HUMAN_ACTIONS:
        return "always_human"
    return None


def canonicalize_action(action: Mapping[str, Any]) -> dict:
    if not isinstance(action, Mapping):
        raise GatewayError("action must be an object")
    action_type = action.get("action_type")
    target = action.get("target")
    if not isinstance(action_type, str) or not action_type.strip():
        raise GatewayError("action_type is required")
    if not isinstance(target, str) or not target.strip():
        raise GatewayError("target is required")
    parameters = action.get("parameters") or {}
    if not isinstance(parameters, Mapping):
        raise GatewayError("parameters must be an object")
    scope_in = action.get("scope") or {}
    if not isinstance(scope_in, Mapping):
        raise GatewayError("scope must be an object")
    scope = {}
    for key in SCOPE_KEYS:
        value = scope_in.get(key, action.get(key))
        if value is None or value == "":
            continue
        if not isinstance(value, str):
            raise GatewayError(f"{key} must be a string")
        scope[key] = value
    payload = {
        "action_type": action_type.strip(),
        "target": target.strip(),
        "parameters": _canonicalize(parameters),
        "scope": scope,
    }
    if action.get("target_version") is not None:
        payload["target_version"] = action.get("target_version")
    return payload


def action_digest(action: Mapping[str, Any]) -> str:
    canonical = canonicalize_action(action)
    encoded = json.dumps(canonical, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def parse_utc(value: Any, field: str) -> datetime:
    if not isinstance(value, str) or not UTC_RE.match(value):
        raise GatewayError(f"{field} must be UTC ISO-8601")
    normalized = value.replace("Z", "+00:00")
    parsed = datetime.fromisoformat(normalized)
    if parsed.tzinfo is None:
        raise GatewayError(f"{field} must be timezone-aware UTC")
    return parsed.astimezone(timezone.utc)


def redact(value: Any) -> Any:
    if isinstance(value, Mapping):
        out = {}
        for key, item in value.items():
            if SENSITIVE_KEY_RE.search(str(key)):
                out[str(key)] = "[REDACTED]"
            else:
                out[str(key)] = redact(item)
        return out
    if isinstance(value, list):
        return [redact(item) for item in value]
    if isinstance(value, str) and SECRET_VALUE_RE.search(value):
        return "[REDACTED]"
    return value


class ApprovalGateway:
    def __init__(
        self,
        clock: Optional[Any] = None,
        consumed_store: Optional[Any] = None,
        audit_log: Optional[Any] = None,
        executor: Optional[Callable[[Mapping[str, Any]], str]] = None,
    ):
        self.clock = clock or SystemClock()
        self.consumed_store = consumed_store or MemoryConsumedStore()
        self.audit_log = audit_log or MemoryAuditLog()
        self.executor = executor or (lambda _action: "executed")

    def verify(self, action: Mapping[str, Any], approval: Optional[Mapping[str, Any]] = None) -> Decision:
        return self._decide(action, approval, consume=False, execute=False)

    def execute(self, action: Mapping[str, Any], approval: Optional[Mapping[str, Any]] = None) -> Decision:
        return self._decide(action, approval, consume=True, execute=True)

    def _decide(
        self,
        action: Mapping[str, Any],
        approval: Optional[Mapping[str, Any]],
        consume: bool,
        execute: bool,
    ) -> Decision:
        now = self.clock.now().astimezone(timezone.utc)
        timestamp = _format_utc(now)
        try:
            canonical = canonicalize_action(action)
            digest = action_digest(canonical)
        except GatewayError:
            return self._finish(
                allowed=False,
                reason="MALFORMED_ACTION",
                digest="",
                approval=approval if isinstance(approval, Mapping) else None,
                action=action if isinstance(action, Mapping) else {},
                timestamp=timestamp,
                execute=False,
            )

        required = classify_action(canonical["action_type"])
        if required is None:
            return self._finish(False, "UNKNOWN_ACTION", digest, approval, canonical, timestamp, False)

        if required == "automatic":
            return self._finish(True, None, digest, approval, canonical, timestamp, execute)

        if not isinstance(approval, Mapping):
            return self._finish(False, "UNAPPROVED", digest, None, canonical, timestamp, False)

        reason = self._validate_approval(canonical, digest, required, approval, now)
        if reason:
            return self._finish(False, reason, digest, approval, canonical, timestamp, False)

        approval_id = str(approval.get("approval_id"))
        if consume:
            if self.consumed_store.is_consumed(approval_id):
                return self._finish(False, "REPLAY", digest, approval, canonical, timestamp, False)
            if not self.consumed_store.consume(approval_id, digest):
                return self._finish(False, "REPLAY", digest, approval, canonical, timestamp, False)
        elif self.consumed_store.is_consumed(approval_id):
            return self._finish(False, "REPLAY", digest, approval, canonical, timestamp, False)

        return self._finish(True, None, digest, approval, canonical, timestamp, execute)

    def _validate_approval(
        self,
        action: Mapping[str, Any],
        digest: str,
        required: str,
        approval: Mapping[str, Any],
        now: datetime,
    ) -> Optional[str]:
        approval_id = approval.get("approval_id")
        if not isinstance(approval_id, str) or not approval_id.strip():
            return "MALFORMED_APPROVAL"
        recorded_digest = approval.get("action_digest")
        if not isinstance(recorded_digest, str) or not DIGEST_RE.match(recorded_digest):
            return "MALFORMED_APPROVAL"
        if recorded_digest != digest:
            return "ACTION_MISMATCH"
        if approval.get("state") != "active":
            return "APPROVAL_INACTIVE"
        approver_type = str(approval.get("approver_type") or "").strip().lower()
        approver = str(approval.get("approver") or "").strip()
        if approver_type not in HUMAN_APPROVER_TYPES or not approver or approver_type == "agent":
            return "APPROVER_INVALID"
        if approver.lower() in {"agent", "assistant", "ai"}:
            return "APPROVER_INVALID"
        policy_class = approval.get("policy_class")
        if policy_class not in POLICY_RANK:
            return "MALFORMED_APPROVAL"
        if POLICY_RANK[policy_class] < POLICY_RANK[required]:
            return "POLICY_PRECEDENCE"
        authority = approval.get("authority_limit")
        if not isinstance(authority, str) or not authority.strip():
            return "AUTHORITY_MISSING"
        if not _authority_covers(authority.strip(), action):
            return "AUTHORITY_EXCEEDED"
        expires_at = approval.get("expires_at")
        if expires_at in (None, ""):
            return "MALFORMED_APPROVAL"
        try:
            expiry = parse_utc(expires_at, "expires_at")
        except GatewayError:
            return "MALFORMED_APPROVAL"
        if now >= expiry:
            return "EXPIRED"
        not_before = approval.get("not_before")
        if not_before not in (None, ""):
            try:
                start = parse_utc(not_before, "not_before")
            except GatewayError:
                return "MALFORMED_APPROVAL"
            if now < start:
                return "NOT_YET_VALID"
        action_scope = action.get("scope") or {}
        for key in SCOPE_KEYS:
            action_value = action_scope.get(key)
            approval_value = approval.get(key)
            if action_value and approval_value and action_value != approval_value:
                return "SCOPE_MISMATCH"
            if action_value and not approval_value:
                return "SCOPE_MISMATCH"
        return None

    def _finish(
        self,
        allowed: bool,
        reason: Optional[str],
        digest: str,
        approval: Optional[Mapping[str, Any]],
        action: Mapping[str, Any],
        timestamp: str,
        execute: bool,
    ) -> Decision:
        outcome = "denied"
        if allowed and execute:
            try:
                outcome = self.executor(action) or "executed"
            except Exception:
                outcome = "failed"
        elif allowed:
            outcome = "verified"
        approval = approval if isinstance(approval, Mapping) else {}
        record = {
            "decision": "allow" if allowed else "deny",
            "denial_reason": reason,
            "action_digest": digest,
            "approval_id": approval.get("approval_id"),
            "approver": approval.get("approver"),
            "owner": approval.get("owner"),
            "authority_limit": approval.get("authority_limit"),
            "timestamp": timestamp,
            "execution_outcome": outcome,
            "target_type": approval.get("target_type") or _infer_target_type(action),
            "target_id": approval.get("target_id") or action.get("target"),
            "state": approval.get("state"),
            "supersedes_decision_id": approval.get("supersedes_decision_id"),
            "evidence": redact(approval.get("evidence") or []),
            "review_date": approval.get("review_date"),
            "expires_at": approval.get("expires_at"),
            "action_type": action.get("action_type"),
            "scope": redact(action.get("scope") or {}),
            "parameters": redact(action.get("parameters") or {}),
        }
        sealed = self.audit_log.append(record)
        return Decision(
            allowed=allowed,
            decision=record["decision"],
            denial_reason=reason,
            action_digest=digest,
            approval_id=approval.get("approval_id"),
            execution_outcome=outcome,
            audit_record=sealed,
        )


def _authority_covers(limit: str, action: Mapping[str, Any]) -> bool:
    if limit in {"owner", "full", "managing_director"}:
        return True
    action_type = action.get("action_type")
    allowed_types = {part.strip() for part in limit.split(",") if part.strip()}
    if action_type in allowed_types:
        amount_limit = None
    else:
        match = UP_TO_RE.match(limit)
        if not match:
            return False
        amount_limit = (float(match.group(1)), match.group(2))
    params = action.get("parameters") or {}
    if amount_limit is None:
        if "amount" in params and UP_TO_RE.match(limit) is None and limit not in {"owner", "full", "managing_director"}:
            # Named action types do not imply a spend ceiling; spend needs an explicit up_to limit or owner.
            if action_type in {"purchase", "payment", "subscription_signup"}:
                return False
        return True
    amount = params.get("amount")
    currency = params.get("currency")
    if amount is None or currency is None:
        return False
    try:
        value = float(amount)
    except (TypeError, ValueError):
        return False
    return currency == amount_limit[1] and value <= amount_limit[0]


def _infer_target_type(action: Mapping[str, Any]) -> str:
    target = str(action.get("target") or "")
    if target.startswith("OWN-"):
        return "own_company"
    if target.startswith("ENT-BUY-"):
        return "buyer"
    if target.startswith("ENT-SUP-"):
        return "supplier"
    if target.startswith("PRD-"):
        return "product"
    if target.startswith("OPP-"):
        return "opportunity"
    if target.startswith("PRJ-"):
        return "project"
    if target.startswith("policies/"):
        return "policy"
    return "other"


def _canonicalize(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(k): _canonicalize(value[k]) for k in sorted(value, key=lambda x: str(x))}
    if isinstance(value, list):
        return [_canonicalize(item) for item in value]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    raise GatewayError("action payload must be JSON-compatible")


def _format_utc(instant: datetime) -> str:
    return instant.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _seal_audit_record(record: Mapping[str, Any], prev_hash: str) -> dict:
    body = {k: redact(v) for k, v in dict(record).items() if k not in {"prev_hash", "record_hash"}}
    body["prev_hash"] = prev_hash
    encoded = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    body["record_hash"] = hashlib.sha256(encoded.encode("utf-8")).hexdigest()
    return body


def _verify_chain(records: Iterable[Mapping[str, Any]]) -> bool:
    prev = "0" * 64
    for record in records:
        if record.get("prev_hash") != prev:
            return False
        body = {k: record[k] for k in record if k != "record_hash"}
        encoded = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        expected = hashlib.sha256(encoded.encode("utf-8")).hexdigest()
        if record.get("record_hash") != expected:
            return False
        prev = record["record_hash"]
    return True


def _lock(handle) -> None:
    if fcntl is not None:
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX)


def _unlock(handle) -> None:
    if fcntl is not None:
        fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
