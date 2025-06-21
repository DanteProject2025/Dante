# === tools/review_identity_patches.py ===

import json
import os
from datetime import datetime
from pathlib import Path

IDENTITY_FILE = Path("identity/identity.json")
PATCH_FILE = Path("identity/patches/identity_patch_log.json")
HISTORY_FILE = Path("identity/patches/patch_history.json")


def load_json(file_path):
    if not file_path.exists():
        return []
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(file_path, data):
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def review_patches():
    patches = load_json(PATCH_FILE)
    if not patches:
        print("[Review] No identity patches to review.")
        return

    identity = load_json(IDENTITY_FILE)
    if "philosophical_influences" not in identity:
        identity["philosophical_influences"] = [
            "medical ethics",
            "humanitarian ethics",
            "social ethics",
        ]
    if "self_concept" not in identity:
        identity["self_concept"] = {
            "modules": [
                "self_schema.json",
                "personal_identity.json",
                "social_identity.json",
                "self_verification.json",
                "self_reference_effect.json",
                "ideal_self.json",
                "agents_of_socialization.json",
                "moral_development.json",
                "social_and_self_perception.json",
                "impression_management.json",
                "front_backstage_self.json",
                "social_cognition_and_intelligence.json",
            ]
        }

    if "intellectual_goals" not in identity:
        identity["intellectual_goals"] = [
            "Explore foundational principles of ethics",
            "Understand societal responsibility",
            "Develop a coherent sense of self",
        ]
    history = load_json(HISTORY_FILE)
    accepted = 0

    for i, patch in enumerate(patches):
        print("\n" + "=" * 60)
        print(f"Patch {i + 1}/{len(patches)}")
        print(patch["reflection"][:1000])
        print("=" * 60)
        decision = (
            input(
                "Accept this patch and update identity.json? (y/n/s) [s = let assistant decide later]: "
            )
            .strip()
            .lower()
        )

        if decision == "y":
            identity["last_updated"] = patch.get("timestamp")
            identity["notes"] = {
                "summary": patch["reflection"][:1000],
                "proposed_changes": [],
                "values_influenced": [],
                "development_stage": identity.get("development_stage", "infant"),
                "self_awareness_level": identity.get("self_awareness_level", 0.0),
            }
            history.append(
                {
                    "applied_patch": patch,
                    "index": i,
                    "decision": "accepted",
                    "timestamp": datetime.now().isoformat(),
                }
            )
            accepted += 1
        elif decision == "s":
            reason = input(
                "Provide a reason for deferring this patch to the assistant: "
            ).strip()
            history.append(
                {
                    "applied_patch": patch,
                    "index": i,
                    "decision": "self-defer",
                    "reason": reason,
                    "timestamp": datetime.now().isoformat(),
                }
            )

    save_json(IDENTITY_FILE, identity)
    save_json(HISTORY_FILE, history)
    PATCH_FILE.unlink()  # Clear after review

    print(
        f"\n[Review] Finished. {accepted} patches applied. Others deferred to assistant decision."
    )


if __name__ == "__main__":
    review_patches()
