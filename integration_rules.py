# === integration_rules.py ===
"""
Module for managing integration rules.
"""

import json
import os

class IntegrationRulesManager:
    def __init__(self, path: str):
        self._path = path

    def load(self) -> dict:
        if not os.path.exists(self._path):
            return {"rules": []}
        with open(self._path, "r", encoding="utf-8") as f:
            return json.load(f)

class IntegrationRule:
    def apply_to_identity(self, identity):
        # Example implementation:
        # from identity.identity import load_identity, save_identity
        # identity = load_identity()
        # action = self._action
        # component = action.get("update_identity_component")
        # delta = action.get("delta")
        # if component and delta is not None:
        #     identity[component] = identity.get(component, 0) + float(delta)
        #     save_identity(identity)

    @property
    def _action(self):
        raise NotImplementedError("Subclasses must implement this property.")

class SpecificIntegrationRule(IntegrationRule):
    def __init__(self, rule_dict):
        self._rule_dict = rule_dict

    @property
    def _action(self):
        action_dict = self._rule_dict.get("action")
        return {k: v for k, v in action_dict.items() if k != "update_identity_component"}

def apply_integration_rules_to_identity(identity, rules):
    for rule in rules:
        rule.apply_to_identity(identity)

# === main.py ===
from integration_rules import IntegrationRulesManager, SpecificIntegrationRule

def load_specific_integration_rules(path: str) -> list[SpecificIntegrationRule]:
    manager = IntegrationRulesManager(path)
    rules = [SpecificIntegrationRule(rule) for rule in manager.load()["rules"]]
    return rules