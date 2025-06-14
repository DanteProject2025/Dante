import json

import pytest

from psychology.domain_manager import DomainManager
from psychology.event_bus import EventBus


class DummyModule:
    def __init__(self):
        self.received = None

    def encode(self, payload):
        self.received = payload


@pytest.fixture(autouse=True)
def clear_eventbus():
    EventBus._subscribers.clear()
    yield
    EventBus._subscribers.clear()


def test_load_learning_modules():
    dm = DomainManager("learning", "dante/learning/learning/*.json")
    modules = set(dm.modules.keys())
    # Verify core modules that reliably exist
    expected = {"associative_learning", "operant_conditioning", "modeling"}
    assert expected.issubset(modules)


def test_learning_to_memory_flow(tmp_path, monkeypatch):
    from psychology.psychology_engine import PsychologyEngine

    # Create minimal registry and rules files
    registry = tmp_path / "registry.json"
    rules = tmp_path / "rules.json"
    registry.write_text(
        json.dumps(
            {
                "dante_psychology": {
                    "registry": {
                        "learning": "unused",
                        "memory": "unused",
                        "development": "unused",
                    }
                }
            }
        )
    )
    rules.write_text(
        json.dumps(
            {
                "interaction_matrix": [
                    {
                        "source_domain": "learning",
                        "source_event": "acquisition_complete",
                        "target_domain": "memory",
                        "target_action": "encode",
                        "mapping": {"stimulus": "content"},
                    }
                ]
            }
        )
    )

    engine = PsychologyEngine(str(registry), str(rules))
    dummy = DummyModule()
    engine.domains["memory"].modules = {"dummy": dummy}

    engine.run_event("learning", "acquisition_complete", {"stimulus": "test_stim"})
    assert dummy.received == {"content": "test_stim"}
