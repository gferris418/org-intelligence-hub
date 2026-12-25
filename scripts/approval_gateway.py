#!/usr/bin/env python3
"""CLI wrapper for the PHA-58 approval gateway.

Commands:
  digest   print the canonical action digest
  verify   evaluate an action and approval without consuming the approval
  execute  evaluate, consume a matching approval, and dry-run the action

Simulation only: caller-supplied approvals are not authenticated. No external
executor is available. An allow result is not live authorization. The execute
command reports a simulated outcome and never sends, publishes, deletes, or pays.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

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
    parse_utc,
)


def _load(path: str | None):
    if not path:
        return None
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _clock(now: str | None):
    if not now:
        return None
    return FrozenClock(parse_utc(now, "now"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    digest = sub.add_parser("digest", help="canonicalize and hash an action payload")
    digest.add_argument("--action-file", required=True)

    for name in ("verify", "execute"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--action-file", required=True)
        cmd.add_argument("--approval-file")
        cmd.add_argument("--now", help="UTC ISO-8601 instant for deterministic simulation only")
        cmd.add_argument("--consumed-store", help="JSONL consumed-approval store")
        cmd.add_argument("--audit-log", help="JSONL append-only audit log")

    args = parser.parse_args(argv)
    if args.command == "digest":
        action = _load(args.action_file)
        print(json.dumps({"action_digest": action_digest(action)}, indent=2))
        return 0

    action = _load(args.action_file)
    approval = _load(args.approval_file)
    consumed = JsonlConsumedStore(args.consumed_store) if args.consumed_store else MemoryConsumedStore()
    audit = JsonlAuditLog(args.audit_log) if args.audit_log else MemoryAuditLog()
    gateway = ApprovalGateway(clock=_clock(args.now), consumed_store=consumed, audit_log=audit)
    result = gateway.execute(action, approval) if args.command == "execute" else gateway.verify(action, approval)
    print(json.dumps(result.to_dict(), indent=2, sort_keys=True))
    return 0 if result.allowed else 2


if __name__ == "__main__":
    sys.exit(main())
