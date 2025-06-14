import pytest

from psychology.identity_module import IdentityModule


@pytest.fixture
def module():
    cfg = {"domain": "identity", "modules": []}
    return IdentityModule(cfg)


def test_identity_response(capsys, module):
    module.update({"info": "test"})
    assert "Identity updated" in capsys.readouterr().out
