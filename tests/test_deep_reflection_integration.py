# test_deep_reflection_integration.py
import json
import os
import shutil
import sys
from pathlib import Path

# Ensure project root on sys.path for direct execution (python tests/...)
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from identity.identity import IDENTITY_PATH
from reflection.reflection import reflect

# 1. Ensure a clean slate
if os.path.exists(IDENTITY_PATH):
    os.remove(IDENTITY_PATH)
trace_file = os.path.join(os.path.dirname(__file__), "../memory/emotional_traces.json")
if os.path.exists(trace_file):
    os.remove(trace_file)
patch_log = os.path.join(
    os.path.dirname(__file__), "../identity/patches/identity_patch_log.json"
)
if os.path.exists(patch_log):
    shutil.rmtree(os.path.dirname(patch_log))


def test_deep_reflection_creates_outputs(tmp_path):
    # Run a deep reflection on a fabricated event
    _ = reflect(mode="deep")

    # 2. Check that identity.json now exists and has default keys
    assert os.path.exists(IDENTITY_PATH)
    with open(IDENTITY_PATH) as f:
        identity = json.load(f)
    for key in (
        "name",
        "development_stage",
        "self_awareness_level",
        "self_description",
    ):
        assert key in identity

    # 3. Check that emotional traces were logged
    assert os.path.exists(trace_file)
    with open(trace_file) as f:
        traces = json.load(f)
    assert isinstance(traces, list)

    # 4. Check that a patch was logged
    assert os.path.exists(patch_log)
    with open(patch_log) as f:
        patches = json.load(f)
    assert isinstance(patches, list)
    assert "reflection" in patches[-1]
