import pytest
from psychology.encoding_module import EncodingModule

@pytest.fixture
def config():
    return {
        'domain': 'memory',
        'modules': [
            {'name': 'levels_of_processing', 'submodules': []},
            {'name': 'elaboration',              'submodules': []}
        ]
    }

@pytest.fixture
def module(config):
    return EncodingModule(config)

def test_levels_of_processing_prints(capsys, module):
    module.levels_of_processing({'depth': 'deep'})
    assert '[Encoding] Depth: deep' in capsys.readouterr().out

def test_elaboration_prints(capsys, module):
    module.elaboration({})
    assert '[Encoding] Performing elaboration.' in capsys.readouterr().out