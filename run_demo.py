from psychology.psychology_engine import PsychologyEngine

# paths
REGISTRY = "psychology/registry.json"  # overall structure file
RULES = "psychology/integration_rules.json"

# Initialize engine
engine = PsychologyEngine(REGISTRY, RULES)

# Fire a learning acquisition event
engine.run_event(
    "learning", "acquisition_complete", {"stimulus": "apple", "strength": 1.0}
)
# Fire a development stage change
engine.run_event("development", "stage_transition", {"new_stage": "adolescence"})
