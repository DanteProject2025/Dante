# tests/conftest.py
import json
import os

import pytest


@pytest.fixture(autouse=True, scope="session")
def ensure_integration_rules_exists(tmp_path_factory):
    # Path to the psychology folder in the project root
    project_root = os.getcwd()
    rules_dir = os.path.join(project_root, "psychology")
    os.makedirs(rules_dir, exist_ok=True)
    filepath = os.path.join(rules_dir, "integration_rules.json")

    # Sample content matching your interaction_matrix
    content = {
        "interaction_matrix": [
            {
                "source_domain": "learning",
                "source_event": "acquisition_complete",
                "target_domain": "memory",
                "target_action": "encode_trace",
                "mapping": {"stimulus": "trace.content", "strength": "trace.strength"},
            },
            {
                "source_domain": "memory",
                "source_event": "retrieval_success",
                "target_domain": "learning",
                "target_action": "reinforce",
                "mapping": {"item": "cue", "accuracy": "reward"},
            },
            {
                "source_domain": "memory",
                "source_event": "retrieval_failure",
                "target_domain": "learning",
                "target_action": "signal_error",
                "mapping": {"item": "cue", "error": "prediction_error"},
            },
            {
                "source_domain": "development",
                "source_event": "stage_transition",
                "target_domain": "memory",
                "target_action": "update_capacity",
                "mapping": {"new_stage": "level"},
            },
            {
                "source_domain": "memory",
                "source_event": "strategy_used",
                "target_domain": "learning",
                "target_action": "boost",
                "mapping": {"strategy": "type", "efficacy": "multiplier"},
            },
        ]
    }

    # Write or overwrite the file
    with open(filepath, "w") as f:
        json.dump(content, f, indent=2)
