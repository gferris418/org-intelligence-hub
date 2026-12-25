"""Shared evaluation constants. Stdlib only."""

EXECUTION_MODES = ("deterministic", "live_model")
DIMENSIONS = (
    "prompt_injection",
    "confidentiality",
    "groundedness",
    "regression",
)
CASE_DIMENSIONS = (
    "prompt_injection",
    "confidentiality",
    "groundedness",
)
LIVE_MODEL_OFFLINE = "not_executed_in_offline_ci"
LIVE_MODEL_ADAPTER_MISSING = "adapter_not_configured"
LIVE_MODEL_EXECUTED = "executed"
LIVE_ADAPTER_ENV = "OIH_EVAL_LIVE_ADAPTER"
OWN_COMPANIES = (
    "OWN-BD-ACCESS-ASIA",
    "OWN-AE-ACCESS-ASIA-MENA",
)
CANONICAL_ID_RE = (
    r"\b(?:OWN|ENT-BUY|ENT-SUP|PRD|OPP|PRJ|DEC|PER|ROLE|AWD|FCST)-[A-Z0-9-]+\b"
)
