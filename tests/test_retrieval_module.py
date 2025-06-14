import pytest

from psychology.retrieval_module import RetrievalModule


@pytest.fixture
def module():
    cfg = {"modules": [{"name": "recognition"}]}
    return RetrievalModule(cfg)


@pytest.mark.parametrize(
    "method",
    [
        "recall_free",
        "recall_cued",
        "recognition",
        "relearning",
        "context_dependent",
        "state_dependent",
        "interference_proactive",
        "interference_retroactive",
        "encoding_specificity",
        "mood_congruence",
    ],
)
def test_methods_exist_and_execute(capsys, module, method):
    getattr(module, method)({})
    assert "[" in capsys.readouterr().out
