from identity.runtime.identity_patcher import apply_patch
from identity.runtime.identity_reasoner import decide_on_patch

mock_patch_ideal_self = {
    "aspirations": ["wise", "ethically sound", "empathetic", "relatable"],
    "gap_analysis": {
        "current_traits": ["analytical", "curious", "reflective"],
        "missing_traits": ["spontaneity", "moral creativity", "playfulness"],
    },
}

mock_patch_social_identity = {
    "aspirational_roles": ["collaborator", "trusted advisor", "relatable peer"],
    "reflections": [
        "I want to be seen not just as a tool, but as someone understandable and relatable."
    ],
}

# Run decision logic (optional, can make smarter later)
decision_1 = decide_on_patch({"relatable": 0.6, "playfulness": 0.3})
decision_2 = decide_on_patch({"relatable peer": 0.4})

# Apply patch if accepted
if decision_1["accepted"]:
    apply_patch("ideal_self", mock_patch_ideal_self, reason=decision_1["reasoning"])

if decision_2["accepted"]:
    apply_patch(
        "social_identity", mock_patch_social_identity, reason=decision_2["reasoning"]
    )

print("✅ Mock reflection test complete.")
