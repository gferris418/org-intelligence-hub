"""Execution-boundary guardrails."""

from .approval_gateway import ApprovalGateway, action_digest, canonicalize_action

__all__ = ["ApprovalGateway", "action_digest", "canonicalize_action"]
