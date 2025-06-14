import pytest

from psychology.memory_strategies_module import MemoryStrategiesModule


@pytest.fixture
def module():
    cfg = {"modules": [{"submodules": [{"name": "chunking"}, {"name": "rehearsal"}]}]}
    return MemoryStrategiesModule(cfg)


def test_chunking_prints(capsys, module):
    module.chunking({"data": "ABCDEF"})
    assert "['ABC', 'DEF']" in capsys.readouterr().out


def test_rehearsal_prints(capsys, module):
    module.rehearsal({"type": "elaborative"})
    assert "Rehearsal mode: elaborative" in capsys.readouterr().out
