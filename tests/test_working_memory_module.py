import pytest

from psychology.working_memory_module import WorkingMemoryModule


@pytest.fixture
def module():
    cfg = {
        "domain": "memory",
        "modules": [
            {"submodules": [{"name": "phonological_loop"}]},
            {"description": "7 items"},
            {"submodules": [{"name": "primacy_effect"}, {"name": "recency_effect"}]},
        ],
    }
    return WorkingMemoryModule(cfg)


def test_maintain_and_storage(capsys: pytest.CaptureFixture[str], module: WorkingMemoryModule):
    module.maintain({"item": "A"})
    out = capsys.readouterr().out
    assert "Maintained: A" in out
    assert module.storage == ["A"]


def test_primacy_and_recency(capsys: pytest.CaptureFixture[str], module: WorkingMemoryModule):
    module.storage = ["X", "Y", "Z"]
    module.primacy_effect({})
    assert "Primacy: X" in capsys.readouterr().out
    module.recency_effect({})
    assert "Recency: Z" in capsys.readouterr().out
