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


class SignedReceiptTests(unittest.TestCase):
    """Ephemeral signing keys; never load an owner or production credential."""

    def setUp(self):
        from datetime import timedelta
        from runtime.guardrails.approval_gateway import SignedApprovalGateway, approval_receipt_bytes
        self.gateway_type = SignedApprovalGateway
        self.receipt_bytes = approval_receipt_bytes
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.key = self.root / "fixture.key"
        self.pub = self.root / "fixture.pub"
        subprocess.run(["/usr/bin/openssl", "genpkey", "-algorithm", "Ed25519", "-out", str(self.key)],
                       check=True, capture_output=True)
        subprocess.run(["/usr/bin/openssl", "pkey", "-in", str(self.key), "-pubout", "-out", str(self.pub)],
                       check=True, capture_output=True)
        self.action = send_action()
        now = datetime.now(timezone.utc)
        self.approval = owner_approval(self.action,
            expires_at=(now + timedelta(hours=1)).isoformat(),
            not_before=(now - timedelta(minutes=1)).isoformat())
        self.db = self.root / "receipts.sqlite"
        self.gateway_type(self.pub.read_bytes(), "fixture", self.db, initialize=True)

    def sign(self, approval, audience="fixture"):
        payload = self.root / "payload"
        signature = self.root / "signature"
        payload.write_bytes(self.receipt_bytes(approval, audience))
        subprocess.run(["/usr/bin/openssl", "pkeyutl", "-sign", "-rawin",
                        "-inkey", str(self.key), "-in", str(payload), "-out", str(signature)],
                       check=True, capture_output=True)
        return signature.read_bytes()

    def verifier(self, audience="fixture"):
        return self.gateway_type(self.pub.read_bytes(), audience, self.db)

    def test_valid_signature_is_simulated_and_persistently_single_use(self):
        signature = self.sign(self.approval)
        first = self.verifier().execute(self.action, self.approval, signature)
        second = self.verifier().execute(self.action, self.approval, signature)
        self.assertTrue(first.allowed)
        self.assertEqual(first.execution_outcome, "simulated")
        self.assertFalse(second.allowed)
        self.assertEqual(second.denial_reason, "REPLAY")

    def test_unsigned_and_tampered_approvals_are_denied(self):
        signature = self.sign(self.approval)
        forged = dict(self.approval, approval_id="different")
        gw = self.verifier()
        self.assertEqual(gw.execute(self.action, self.approval, b"").denial_reason,
                         "UNAUTHENTICATED_APPROVAL")
        self.assertEqual(gw.execute(self.action, forged, signature).denial_reason,
                         "UNAUTHENTICATED_APPROVAL")
        self.assertTrue(gw.execute(self.action, self.approval, signature).allowed)

    def test_receipt_signed_by_untrusted_key_is_denied(self):
        other_key = self.root / "other.key"
        subprocess.run(["/usr/bin/openssl", "genpkey", "-algorithm", "Ed25519",
                        "-out", str(other_key)], check=True, capture_output=True)
        self.key = other_key
        signature = self.sign(self.approval)
        self.assertEqual(self.verifier().execute(self.action, self.approval, signature).denial_reason,
                         "UNAUTHENTICATED_APPROVAL")

    def test_unbound_scope_dimension_is_denied(self):
        signature = self.sign(self.approval)
        changed = send_action()
        changed["scope"]["industry"] = "unexpected"
        self.assertFalse(self.verifier().execute(changed, self.approval, signature).allowed)

    def test_signed_audit_chain_survives_process_restart(self):
        import sqlite3
        from runtime.guardrails.approval_gateway import _verify_chain
        signature = self.sign(self.approval)
        self.verifier().execute(self.action, self.approval, signature)
        self.verifier().execute(self.action, self.approval, signature)
        with sqlite3.connect(self.db) as conn:
            records = [json.loads(row[0]) for row in
                       conn.execute("SELECT record FROM receipt_audit ORDER BY seq")]
        self.assertEqual(len(records), 2)
        self.assertTrue(_verify_chain(records))
        self.assertEqual(records[0]["execution_outcome"], "simulated")
        self.assertEqual(records[1]["denial_reason"], "REPLAY")

    def test_signature_cannot_cross_deployment_audience(self):
        signature = self.sign(self.approval, "other")
        self.assertEqual(self.verifier().execute(self.action, self.approval, signature).denial_reason,
                         "UNAUTHENTICATED_APPROVAL")

    def test_valid_signature_does_not_override_action_binding_or_expiry(self):
        signature = self.sign(self.approval)
        changed = send_action(target="different")
        self.assertEqual(self.verifier().execute(changed, self.approval, signature).denial_reason,
                         "ACTION_MISMATCH")
        from datetime import timedelta
        now = datetime.now(timezone.utc)
        expired = dict(self.approval, expires_at=(now - timedelta(minutes=1)).isoformat(),
                       not_before=(now - timedelta(hours=1)).isoformat())
        self.assertEqual(self.verifier().execute(self.action, expired, self.sign(expired)).denial_reason,
                         "EXPIRED")

    def test_consumption_and_audit_rollback_together(self):
        import sqlite3
        gw = self.verifier()
        signature = self.sign(self.approval)
        with sqlite3.connect(self.db) as conn:
            conn.execute("CREATE TRIGGER fail_audit BEFORE INSERT ON receipt_audit "
                         "BEGIN SELECT RAISE(ABORT, 'fixture failure'); END")
        from runtime.guardrails.approval_gateway import GatewayError
        with self.assertRaises(GatewayError):
            gw.execute(self.action, self.approval, signature)
        with sqlite3.connect(self.db) as conn:
            self.assertEqual(conn.execute("SELECT count(*) FROM consumed_receipts").fetchone()[0], 0)
            conn.execute("DROP TRIGGER fail_audit")
        self.assertTrue(gw.execute(self.action, self.approval, signature).allowed)
        with sqlite3.connect(self.db) as conn:
            self.assertEqual(conn.execute("SELECT count(*) FROM receipt_audit").fetchone()[0], 1)

    def test_receipt_requires_bounded_validity_window(self):
        from datetime import timedelta
        gw = self.verifier()
        for receipt in (
            dict(self.approval, not_before=None),
            dict(self.approval, expires_at=(datetime.now(timezone.utc) + timedelta(days=2)).isoformat()),
        ):
            self.assertEqual(gw.execute(self.action, receipt, self.sign(receipt)).denial_reason,
                             "INVALID_RECEIPT_WINDOW")

    def test_store_cannot_be_silently_recreated(self):
        from runtime.guardrails.approval_gateway import GatewayError
        self.verifier()
        self.db.rename(self.root / "saved.sqlite")
        with self.assertRaises(GatewayError):
            self.gateway_type(self.pub.read_bytes(), "fixture", self.db)
        self.assertFalse(self.db.exists())

    def test_initialization_cannot_overwrite_existing_store(self):
        from runtime.guardrails.approval_gateway import GatewayError
        gw = self.verifier()
        signature = self.sign(self.approval)
        self.assertTrue(gw.execute(self.action, self.approval, signature).allowed)
        with self.assertRaises(GatewayError):
            self.gateway_type(self.pub.read_bytes(), "fixture", self.db, initialize=True)
        self.assertEqual(self.verifier().execute(self.action, self.approval, signature).denial_reason,
                         "REPLAY")

    def test_store_is_bound_to_deployment_audience(self):
        from runtime.guardrails.approval_gateway import GatewayError
        self.verifier()
        with self.assertRaises(GatewayError):
            self.verifier("other")

    def test_rotation_preserves_replay_and_disables_old_instances(self):
        from runtime.guardrails.approval_gateway import GatewayError
        old = self.verifier()
        signature = self.sign(self.approval)
        self.assertTrue(old.execute(self.action, self.approval, signature).allowed)
        other_key = self.root / "rotated.key"
        other_pub = self.root / "rotated.pub"
        subprocess.run(["/usr/bin/openssl", "genpkey", "-algorithm", "Ed25519",
                        "-out", str(other_key)], check=True, capture_output=True)
        subprocess.run(["/usr/bin/openssl", "pkey", "-in", str(other_key), "-pubout",
                        "-out", str(other_pub)], check=True, capture_output=True)
        with self.assertRaises(GatewayError):
            self.gateway_type(other_pub.read_bytes(), "fixture", self.db)
        old.rotate_key(other_pub.read_bytes())
        with self.assertRaises(GatewayError):
            old.execute(self.action, self.approval, signature)
        current = self.gateway_type(other_pub.read_bytes(), "fixture", self.db)
        self.key = other_key
        self.assertEqual(current.execute(self.action, self.approval, self.sign(self.approval)).denial_reason,
                         "REPLAY")
        with self.assertRaises(GatewayError):
            current.rotate_key(self.pub.read_bytes())

    def test_revocation_stops_all_receipt_decisions(self):
        from runtime.guardrails.approval_gateway import GatewayError
        gw = self.verifier()
        signature = self.sign(self.approval)
        gw.revoke_key()
        with self.assertRaises(GatewayError):
            gw.execute(self.action, self.approval, signature)
        with self.assertRaises(GatewayError):
            self.verifier()

    def _snapshot_checkpoint(self, path):
        """Test-only checkpoint; an operator retains production evidence separately."""
        import hashlib
        import sqlite3
        from contextlib import closing
        from runtime.guardrails.approval_gateway import _verify_chain
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as conn:
            self.assertEqual(conn.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
            self.assertEqual(conn.execute("PRAGMA foreign_key_check").fetchall(), [])
            state = {
                "consumed": conn.execute("SELECT * FROM consumed_receipts ORDER BY approval_id").fetchall(),
                "audit": conn.execute("SELECT * FROM receipt_audit ORDER BY seq").fetchall(),
                "keys": conn.execute("SELECT * FROM receipt_keys ORDER BY fingerprint").fetchall(),
                "config": conn.execute("SELECT * FROM receipt_config ORDER BY id").fetchall(),
            }
        self.assertTrue(_verify_chain([json.loads(row[1]) for row in state["audit"]]))
        return hashlib.sha256(json.dumps(state, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

    def _backup_fixture(self, target):
        import sqlite3
        from contextlib import closing
        with closing(sqlite3.connect(self.db.as_uri() + "?mode=ro", uri=True)) as source:
            with closing(sqlite3.connect(target)) as destination:
                source.backup(destination)

    def test_current_backup_restores_consumed_receipt_in_fresh_process(self):
        signature = self.sign(self.approval)
        self.assertTrue(self.verifier().execute(self.action, self.approval, signature).allowed)
        checkpoint = self._snapshot_checkpoint(self.db)
        restored = self.root / "restored.sqlite"
        self._backup_fixture(restored)
        self.assertEqual(checkpoint, self._snapshot_checkpoint(restored))
        # Separate process gets public key and request only, never private-key bytes.
        # This is restart/recovery evidence, not an OS permission isolation test.
        request = json.dumps({"action": self.action, "approval": self.approval,
                              "signature": signature.hex()})
        code = (
            "import json,sys; from pathlib import Path; "
            "from runtime.guardrails.approval_gateway import SignedApprovalGateway; "
            "q=json.load(sys.stdin); "
            "g=SignedApprovalGateway(Path(sys.argv[1]).read_bytes(),'fixture',sys.argv[2]); "
            "print(json.dumps(g.execute(q['action'],q['approval'],bytes.fromhex(q['signature'])).to_dict()))"
        )
        result = subprocess.run([sys.executable, "-c", code, str(self.pub), str(restored)],
                                input=request, text=True, capture_output=True, check=True,
                                cwd=ROOT, timeout=30)
        self.assertEqual(json.loads(result.stdout)["denial_reason"], "REPLAY")
        self.assertNotEqual(checkpoint, self._snapshot_checkpoint(restored))

    def test_stale_backup_fails_checkpoint_comparison_after_consumption_and_revocation(self):
        stale = self.root / "stale.sqlite"
        self._backup_fixture(stale)
        gw = self.verifier()
        self.assertTrue(gw.execute(self.action, self.approval, self.sign(self.approval)).allowed)
        gw.revoke_key()
        frozen_checkpoint = self._snapshot_checkpoint(self.db)
        # A structurally valid but stale backup cannot be accepted against
        # the independently retained latest checkpoint.
        self.assertNotEqual(self._snapshot_checkpoint(stale), frozen_checkpoint)
        current = self.root / "current.sqlite"
        self._backup_fixture(current)
        self.assertEqual(self._snapshot_checkpoint(current), frozen_checkpoint)
        from runtime.guardrails.approval_gateway import GatewayError
        with self.assertRaises(GatewayError):
            self.gateway_type(self.pub.read_bytes(), "fixture", current)

    def test_concurrent_consumption_has_one_winner(self):
        from concurrent.futures import ThreadPoolExecutor
        signature = self.sign(self.approval)
        gateways = [self.verifier(), self.verifier()]
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda gw: gw.execute(self.action, self.approval, signature), gateways))
        self.assertEqual(sum(r.allowed for r in results), 1)
        self.assertIn("REPLAY", [r.denial_reason for r in results])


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
