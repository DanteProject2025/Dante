import json

import pytest

from psychology.development_module import DevelopmentModule
from psychology.memory_module import MemoryModule
from psychology.psychology_engine import PsychologyEngine


@pytest.fixture
def engine(tmp_path):
    reg = tmp_path / "r.json"
    rules = tmp_path / "rules.json"
    reg.write_text(
        json.dumps(
            {"dante_psychology": {"registry": {"development": "", "memory": ""}}}
        )
    )
    rules.write_text(
        json.dumps(
            {
                "interaction_matrix": [
                    {
                        "source_domain": "development",
                        "source_event": "stage_transition",
                        "target_domain": "memory",
                        "target_action": "update_capacity",
                        "mapping": {"new_stage": "new_stage"},
                    }
                ]
            }
        )
    )
    eng = PsychologyEngine(str(reg), str(rules))
    eng.domains["memory"].modules = {"dummy": MemoryModule({"domain": "memory"})}
    return eng


def test_update_capacity_prints(capsys, engine):
    engine.run_event("development", "stage_transition", {"new_stage": "adult"})
    assert "Memory capacity updated to stage adult" in capsys.readouterr().out
