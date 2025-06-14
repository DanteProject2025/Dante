import pytest

from psychology.memory_types_module import MemoryTypesModule


@pytest.fixture
def module():
    cfg = {"modules": [{"name": "iconic", "description": "visual"}]}
    return MemoryTypesModule(cfg)


def test_on_event_access(capsys, module):
    module.on_event({"memory_type": "iconic"})
    assert "Accessing iconic memory: visual" in capsys.readouterr().out
