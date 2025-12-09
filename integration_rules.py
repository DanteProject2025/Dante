"""
Integration rule helpers for reflection and identity patching.

This module is intentionally lightweight: reflection uses it to
load rule definitions and apply any identity-related updates
without crashing when rules are missing or malformed.
"""

import json
import os
from typing import Any, Dict, List

from identity.identity import patch_identity

DEFAULT_RULES: Dict[str, List[Dict[str, Any]]] = {"rules": []}


def load_integration_rules(path: str) -> Dict[str, List[Dict[str, Any]]]:
    """
    Load integration rules from a JSON file. Supports both the
    expected {"rules": [...]} shape and the psychology engine
    {"interaction_matrix": [...]} shape for forward compatibility.
    """
    if not path or not os.path.exists(path):
        return DEFAULT_RULES

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return DEFAULT_RULES

    if "rules" in data:
        return data

    # Convert interaction_matrix to rules with trigger placeholders
    if "interaction_matrix" in data:
        converted = []
        for rule in data.get("interaction_matrix", []):
            trigger = {
                "domain": rule.get("source_domain", "unknown"),
                "event": rule.get("source_event", "event"),
            }
            converted.append(
                {
                    "trigger": trigger,
                    "identity_updates": rule.get("identity_updates", {}),
                }
            )
        return {"rules": converted}

    return DEFAULT_RULES


def apply_rule_to_identity(rule: Dict[str, Any]) -> None:
    """
    Apply identity-related updates described in a rule.
    Expected keys: "identity_updates" or "updates".
    """
    updates = rule.get("identity_updates") or rule.get("updates") or {}
    if not updates:
        return
    try:
        patch_identity(updates)
    except Exception:
        # Fail-soft; reflection should not crash on patch failure.
        return
