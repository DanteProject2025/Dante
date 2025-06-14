import json

import pytest

from psychology.domain_manager import DomainManager

RULES_FILE = "psychology/integration_rules.json"
REQUIRED_KEYS = {
    "source_domain",
    "source_event",
    "target_domain",
    "target_action",
    "mapping",
}


def test_rule_structure():
    data = json.load(open(RULES_FILE))
    rules = data.get("interaction_matrix", [])
    assert rules, "No rules found in integration_rules.json"
    for rule in rules:
        assert REQUIRED_KEYS.issubset(rule.keys()), f"Missing keys in rule: {rule}"
        assert isinstance(rule["mapping"], dict), "mapping must be a dict"
