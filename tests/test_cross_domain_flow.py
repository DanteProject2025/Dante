import json

import pytest

from psychology.learning_module import LearningModule
from psychology.memory_module import MemoryModule
from psychology.psychology_engine import PsychologyEngine


@pytest.fixture
def engine(tmp_path):
    reg = tmp_path / "r.json"
    rules = tmp_path / "rules.json"
    reg.write_text(
        json.dumps(
            {
                "dante_psychology": {
                    "registry": {"learning": "", "memory": "", "development": ""}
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
                        "target_action": "encode_trace",
                        "mapping": {"stimulus": "stimulus", "strength": "strength"},
                    }
                ]
            }
        )
    )
    eng = PsychologyEngine(str(reg), str(rules))
    eng.domains["learning"].modules = {"dummy": LearningModule({"domain": "learning"})}
    eng.domains["memory"].modules = {"dummy": MemoryModule({"domain": "memory"})}
    return eng


def test_learning_to_memory_trace(engine):
    engine.run_event(
        "learning", "acquisition_complete", {"stimulus": "foo", "strength": 2}
    )
    assert engine.domains["memory"].modules["dummy"].traces.get("foo") == 2
