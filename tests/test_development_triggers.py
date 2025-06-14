import json

import pytest

from psychology.domain_manager import DomainManager


def test_development_rule_exists():
    rules = json.load(open("psychology/integration_rules.json"))["interaction_matrix"]
    dev_rules = [
        r
        for r in rules
        if r["source_domain"] == "development"
        and r["source_event"] == "stage_transition"
    ]
    assert (
        dev_rules
    ), "No development.stage_transition rule found in integration_rules.json"
