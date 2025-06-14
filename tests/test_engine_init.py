import json

import pytest

from psychology.psychology_engine import PsychologyEngine


@pytest.fixture
def registry_path(tmp_path):
    content = {
        "dante_psychology": {
            "registry": {
                "learning": "dante/learning/learning/*.json",
                "memory": "dante/learning/memory/*.json",
                "development": "dante/learning/development/*.json",
            }
        }
    }
    f = tmp_path / "registry.json"
    f.write_text(json.dumps(content))
    return str(f)


@pytest.fixture
def rules_path(tmp_path):
    content = {"interaction_matrix": []}
    f = tmp_path / "integration_rules.json"
    f.write_text(json.dumps(content))
    return str(f)


def test_engine_initialization(registry_path, rules_path):
    engine = PsychologyEngine(registry_path, rules_path)
    assert set(engine.domains.keys()) >= {"learning", "memory", "development"}
    for manager in engine.domains.values():
        assert isinstance(manager.modules, dict)
