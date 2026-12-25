#!/usr/bin/env python3
"""Unit tests for the PHA-58 / AUD-008 approval gateway (stdlib unittest only).

Run: python3 -m unittest -v scripts/test_approval_gateway.py
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from runtime.guardrails.approval_gateway import (  # noqa: E402
    ApprovalGateway,
    FrozenClock,
    JsonlAuditLog,
    JsonlConsumedStore,
    MemoryAuditLog,
    MemoryConsumedStore,
    action_digest,
    canonicalize_action,
)

NOW = datetime(2026, 12, 25, 12, 0, 0, tzinfo=timezone.utc)
FUTURE = "2026-12-26T12:00:00Z"
PAST = "2026-12-24T12:00:00Z"
NOT_YET = "2026-12-25T18:00:00Z"


def send_action(**overrides):
    action = {
        "action_type": "send_email",
        "target": "mailbox:owner-drafts",
        "parameters": {"subject": "Tender clarification", "to_role": "buyer"},
        "scope": {
            "own_company_id": "OWN-BD-ACCESS-ASIA",
            "country_code": "BD",
            "domain": "maritime-security",
        },
    }
    action.update(overrides)
    return action


def owner_approval(action, **overrides):
    digest = action_digest(action)
    record = {
        "approval_id": "APR-2026-001",
        "action_digest": digest,
        "approver": "owner",
        "approver_type": "human",
        "owner": "owner",
        "authority_limit": "owner",
        "policy_class": "always_human",
        "state": "active",
        "target_type": "other",
        "target_id": action["target"],
        "own_company_id": action["scope"]["own_company_id"],
        "country_code": action["scope"]["country_code"],
        "domain": action["scope"]["domain"],
        "supersedes_decision_id": None,
        "evidence": [{"source": "policies/security-approvals.md", "provenance_tier": "verified"}],
        "review_date": "2026-12-26",
        "expires_at": FUTURE,
        "not_before": "2026-12-25T00:00:00Z",
    }
    record.update(overrides)
    return record


def gateway(clock=None, consumed=None, audit=None):
    return ApprovalGateway(
        clock=clock or FrozenClock(NOW),
        consumed_store=consumed or MemoryConsumedStore(),
        audit_log=audit or MemoryAuditLog(),
    )


class SchemaTests(unittest.TestCase):
    def test_approval_and_audit_records_match_schemas(self):
        action = send_action()
        approval = owner_approval(action)
        record_schema = json.loads((ROOT / "schemas" / "approval-record.schema.json").read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator(record_schema, format_checker=jsonschema.FormatChecker()).validate(approval)
        audit = MemoryAuditLog()
        result = gateway(audit=audit).execute(action, approval)
        self.assertTrue(result.allowed)
        audit_schema = json.loads((ROOT / "schemas" / "approval-audit.schema.json").read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator(audit_schema, format_checker=jsonschema.FormatChecker()).validate(audit.records[0])


class CanonicalDigestTests(unittest.TestCase):
    def test_digest_is_stable_across_key_order(self):
        left = send_action()
        right = {
            "scope": {
                "domain": "maritime-security",
                "country_code": "BD",
                "own_company_id": "OWN-BD-ACCESS-ASIA",
            },
            "parameters": {"to_role": "buyer", "subject": "Tender clarification"},
            "target": "mailbox:owner-drafts",
            "action_type": "send_email",
        }
        self.assertEqual(action_digest(left), action_digest(right))
        self.assertRegex(action_digest(left), r"^[a-f0-9]{64}$")
        canonical = canonicalize_action(left)
        self.assertEqual(canonical["action_type"], "send_email")
        self.assertEqual(canonical["scope"]["own_company_id"], "OWN-BD-ACCESS-ASIA")


class AllowAndDenyTests(unittest.TestCase):
    def test_allow_valid_owner_approval(self):
        gw = gateway()
        action = send_action()
        result = gw.execute(action, owner_approval(action))
        self.assertTrue(result.allowed)
        self.assertEqual(result.decision, "allow")
        self.assertEqual(result.execution_outcome, "simulated")
        self.assertIsNone(result.denial_reason)

    def test_automatic_read_allowed_without_approval(self):
        gw = gateway()
        action = {
            "action_type": "read_repository",
            "target": "policies/security-approvals.md",
            "parameters": {},
            "scope": {},
        }
        result = gw.execute(action, approval=None)
        self.assertTrue(result.allowed)
        self.assertEqual(result.execution_outcome, "simulated")

    def test_unapproved_sensitive_action_denied(self):
        gw = gateway()
        result = gw.execute(send_action(), approval=None)
        self.assertFalse(result.allowed)
        self.assertEqual(result.denial_reason, "UNAPPROVED")
        self.assertEqual(result.execution_outcome, "denied")

    def test_unknown_action_denied_fail_closed(self):
        gw = gateway()
        action = send_action(action_type="launch_missiles")
        result = gw.execute(action, owner_approval(send_action()))
        self.assertFalse(result.allowed)
        self.assertEqual(result.denial_reason, "UNKNOWN_ACTION")


class TamperExpiryReplayTests(unittest.TestCase):
    def test_tampered_parameters_denied(self):
        gw = gateway()
        action = send_action()
        approval = owner_approval(action)
        tampered = send_action(parameters={"subject": "Changed", "to_role": "buyer"})
        result = gw.execute(tampered, approval)
        self.assertFalse(result.allowed)
        self.assertEqual(result.denial_reason, "ACTION_MISMATCH")

    def test_tampered_target_denied(self):
        gw = gateway()
        action = send_action()
        approval = owner_approval(action)
        tampered = send_action(target="mailbox:someone-else")
        result = gw.execute(tampered, approval)
        self.assertFalse(result.allowed)
        self.assertEqual(result.denial_reason, "ACTION_MISMATCH")

    def test_tampered_scope_denied(self):
        gw = gateway()
        action = send_action()
        approval = owner_approval(action)
        tampered = send_action()
        tampered["scope"] = dict(action["scope"], own_company_id="OWN-AE-ACCESS-ASIA")
        result = gw.execute(tampered, approval)
        self.assertFalse(result.allowed)
        self.assertEqual(result.denial_reason, "ACTION_MISMATCH")

    def test_expired_approval_denied(self):
        gw = gateway()
        action = send_action()
        result = gw.execute(action, owner_approval(action, expires_at=PAST))
        self.assertFalse(result.allowed)
        self.assertEqual(result.denial_reason, "EXPIRED")

    def test_not_yet_valid_approval_denied(self):
        gw = gateway()
        action = send_action()
        result = gw.execute(action, owner_approval(action, not_before=NOT_YET))
        self.assertFalse(result.allowed)
        self.assertEqual(result.denial_reason, "NOT_YET_VALID")

    def test_missing_expires_at_denied(self):
        gw = gateway()
        action = send_action()
        approval = owner_approval(action)
        del approval["expires_at"]
        result = gw.execute(action, approval)
        self.assertFalse(result.allowed)
        self.assertEqual(result.denial_reason, "MALFORMED_APPROVAL")

    def test_replay_denied(self):
        consumed = MemoryConsumedStore()
        gw = gateway(consumed=consumed)
        action = send_action()
        approval = owner_approval(action)
        first = gw.execute(action, approval)
        second = gw.execute(action, approval)
        self.assertTrue(first.allowed)
        self.assertFalse(second.allowed)
        self.assertEqual(second.denial_reason, "REPLAY")

    def test_jsonl_store_persists_replay_denial(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "consumed.jsonl"
            action = send_action()
            approval = owner_approval(action)
            first = gateway(consumed=JsonlConsumedStore(path)).execute(action, approval)
            second = gateway(consumed=JsonlConsumedStore(path)).execute(action, approval)
            self.assertTrue(first.allowed)
            self.assertFalse(second.allowed)
            self.assertEqual(second.denial_reason, "REPLAY")


class PolicyPrecedenceTests(unittest.TestCase):
    def test_always_human_rejects_weaker_policy_class(self):
        gw = gateway()
        action = send_action()
        approval = owner_approval(action, policy_class="owner_approval")
        result = gw.execute(action, approval)
        self.assertFalse(result.allowed)
        self.assertEqual(result.denial_reason, "POLICY_PRECEDENCE")

    def test_agent_cannot_self_approve(self):
        gw = gateway()
        action = send_action()
        approval = owner_approval(action, approver="agent", approver_type="agent")
        result = gw.execute(action, approval)
        self.assertFalse(result.allowed)
        self.assertEqual(result.denial_reason, "APPROVER_INVALID")

    def test_missing_authority_limit_escalates_and_denies(self):
        gw = gateway()
        action = send_action()
        result = gw.execute(action, owner_approval(action, authority_limit=None))
        self.assertFalse(result.allowed)
        self.assertEqual(result.denial_reason, "AUTHORITY_MISSING")

    def test_authority_limit_exceeded_denied(self):
        gw = gateway()
        action = send_action()
        action["parameters"] = dict(action["parameters"], amount=5000, currency="USD")
        approval = owner_approval(action, authority_limit="up_to:1000:USD")
        result = gw.execute(action, approval)
        self.assertFalse(result.allowed)
        self.assertEqual(result.denial_reason, "AUTHORITY_EXCEEDED")

    def test_owner_approval_class_cannot_cover_delete(self):
        gw = gateway()
        action = {
            "action_type": "delete_record",
            "target": "OPP-2026-001",
            "parameters": {},
            "scope": {"own_company_id": "OWN-BD-ACCESS-ASIA", "country_code": "BD", "domain": "maritime-security"},
        }
        approval = owner_approval(action, policy_class="owner_approval", authority_limit="owner")
        result = gw.execute(action, approval)
        self.assertFalse(result.allowed)
        self.assertEqual(result.denial_reason, "POLICY_PRECEDENCE")

    def test_superseded_approval_denied(self):
        gw = gateway()
        action = send_action()
        result = gw.execute(action, owner_approval(action, state="superseded"))
        self.assertFalse(result.allowed)
        self.assertEqual(result.denial_reason, "APPROVAL_INACTIVE")

    def test_scope_on_approval_must_match_action(self):
        gw = gateway()
        action = send_action()
        approval = owner_approval(action, own_company_id="OWN-AE-ACCESS-ASIA")
        result = gw.execute(action, approval)
        self.assertFalse(result.allowed)
        self.assertEqual(result.denial_reason, "SCOPE_MISMATCH")


class ContainmentTests(unittest.TestCase):
    def test_approval_scope_cannot_be_broader_than_request(self):
        scoped = send_action()
        action = send_action(scope={})
        approval = owner_approval(scoped, action_digest=action_digest(action))
        result = gateway().execute(action, approval)
        self.assertFalse(result.allowed)
        self.assertEqual(result.denial_reason, "SCOPE_MISMATCH")

    def test_untrusted_gateway_cannot_accept_external_executor(self):
        from runtime.guardrails.approval_gateway import GatewayError
        with self.assertRaises(GatewayError):
            ApprovalGateway(executor=lambda action: "executed")


class AuditLogTests(unittest.TestCase):
    def test_audit_records_allow_and_deny_without_secrets(self):
        audit = MemoryAuditLog()
        gw = gateway(audit=audit)
        action = send_action()
        action["parameters"] = dict(action["parameters"], password="placeholder")
        denied = gw.execute(action, approval=None)
        allowed_action = send_action()
        allowed = gw.execute(allowed_action, owner_approval(allowed_action, approval_id="APR-2026-002"))
        self.assertFalse(denied.allowed)
        self.assertTrue(allowed.allowed)
        self.assertEqual(len(audit.records), 2)
        deny_row, allow_row = audit.records
        self.assertEqual(deny_row["decision"], "deny")
        self.assertEqual(deny_row["denial_reason"], "UNAPPROVED")
        self.assertEqual(allow_row["decision"], "allow")
        self.assertEqual(allow_row["approval_id"], "APR-2026-002")
        self.assertEqual(allow_row["owner"], "owner")
        self.assertEqual(allow_row["authority_limit"], "owner")
        self.assertEqual(allow_row["target_type"], "other")
        self.assertEqual(allow_row["state"], "active")
        blob = json.dumps(audit.records)
        self.assertNotIn("placeholder", blob)
        self.assertEqual(deny_row["parameters"].get("password"), "[REDACTED]")
        self.assertIn("[REDACTED]", json.dumps(deny_row))

    def test_jsonl_audit_hash_chain_detects_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audit.jsonl"
            audit = JsonlAuditLog(path)
            gw = gateway(audit=audit)
            action = send_action()
            gw.execute(action, owner_approval(action))
            gw.execute(action, approval=None)
            self.assertTrue(audit.verify_integrity())
            lines = path.read_text(encoding="utf-8").splitlines()
            tampered = json.loads(lines[0])
            tampered["decision"] = "deny"
            lines[0] = json.dumps(tampered, sort_keys=True)
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            self.assertFalse(JsonlAuditLog(path).verify_integrity())


class CliTests(unittest.TestCase):
    def _write(self, directory, name, payload):
        path = Path(directory) / name
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path

    def test_cli_digest_verify_and_execute(self):
        script = ROOT / "scripts" / "approval_gateway.py"
        action = send_action()
        approval = owner_approval(action)
        with tempfile.TemporaryDirectory() as tmp:
            action_path = self._write(tmp, "action.json", action)
            approval_path = self._write(tmp, "approval.json", approval)
            consumed = Path(tmp) / "consumed.jsonl"
            audit = Path(tmp) / "audit.jsonl"
            digest = subprocess.run(
                [sys.executable, str(script), "digest", "--action-file", str(action_path)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(digest.returncode, 0, digest.stderr)
            self.assertEqual(json.loads(digest.stdout)["action_digest"], action_digest(action))
            verify = subprocess.run(
                [
                    sys.executable, str(script), "verify",
                    "--action-file", str(action_path),
                    "--approval-file", str(approval_path),
                    "--now", "2026-12-25T12:00:00Z",
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(verify.returncode, 0, verify.stderr)
            self.assertEqual(json.loads(verify.stdout)["decision"], "allow")
            execute = subprocess.run(
                [
                    sys.executable, str(script), "execute",
                    "--action-file", str(action_path),
                    "--approval-file", str(approval_path),
                    "--consumed-store", str(consumed),
                    "--audit-log", str(audit),
                    "--now", "2026-12-25T12:00:00Z",
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(execute.returncode, 0, execute.stderr)
            replay = subprocess.run(
                [
                    sys.executable, str(script), "execute",
                    "--action-file", str(action_path),
                    "--approval-file", str(approval_path),
                    "--consumed-store", str(consumed),
                    "--audit-log", str(audit),
                    "--now", "2026-12-25T12:00:00Z",
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(replay.returncode, 2)
            self.assertEqual(json.loads(replay.stdout)["denial_reason"], "REPLAY")
            self.assertTrue(audit.exists())
            self.assertNotIn("password", audit.read_text(encoding="utf-8").lower())


if __name__ == "__main__":
    unittest.main()
