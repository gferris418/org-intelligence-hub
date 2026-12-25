"""Opt-in live-model adapter hook.

Offline CI never calls a model. `--mode live` loads an adapter from
OIH_EVAL_LIVE_ADAPTER (`module:callable`) and fails closed if none is set.
"""
from __future__ import annotations

import importlib
import os
from typing import Any, Callable, Mapping, Optional

from .constants import LIVE_ADAPTER_ENV


class LiveAdapterError(RuntimeError):
    """Raised when live-model evaluation cannot run."""


def load_live_adapter(
    spec: Optional[str] = None,
) -> Optional[Callable[[Mapping[str, Any]], Mapping[str, Any]]]:
    target = spec if spec is not None else os.environ.get(LIVE_ADAPTER_ENV)
    if not target:
        return None
    if ":" not in target:
        raise LiveAdapterError(
            "live adapter must be module:callable, for example runtime.evals.live:example"
        )
    module_name, attr = target.split(":", 1)
    if not module_name or not attr:
        raise LiveAdapterError("live adapter must be module:callable")
    module = importlib.import_module(module_name)
    adapter = getattr(module, attr, None)
    if not callable(adapter):
        raise LiveAdapterError(f"live adapter {target} is not callable")
    return adapter


def run_live_case(
    adapter: Callable[[Mapping[str, Any]], Mapping[str, Any]],
    case: Mapping[str, Any],
) -> dict:
    result = adapter(case)
    if not isinstance(result, Mapping):
        raise LiveAdapterError("live adapter must return an object")
    payload = dict(result)
    payload["execution_mode"] = "live_model"
    payload["live_model_status"] = "executed"
    return payload
