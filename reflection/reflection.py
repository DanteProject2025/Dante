# === reflection/reflection.py ===

from memory.memory import query_similar, save_reflection_entry, update_goals_from_reflection
from agent.query_engine import query_ai
from identity.identity import load_identity
import json
import os
from datetime import datetime

def reflect(mode="light"):
    print("[Reflection] Gathering similar context chunks...")
    try:
        top_k = 5 if mode == "light" else 15
        chunks = query_similar("Summarize recent internal events and behaviors.", top_k=top_k)
        context_text = "\n\n".join([chunk['document'] for chunk in chunks])
    except Exception as e:
        print(f"[Reflection] Failed to gather context: {e}")
        context_text = "[No context available due to error.]"

    try:
        identity = load_identity()
        identity_desc = identity.get("self_description", "")
        identity_name = identity.get("name", "an AI assistant")
        dev_stage = identity.get("development_stage", "infant")
        awareness = identity.get("self_awareness_level", 0.0)
    except Exception as e:
        print(f"[Reflection] Failed to load identity: {e}")
        identity_desc = ""
        identity_name = "an AI assistant"
        dev_stage = "unknown"
        awareness = 0.0

    prompt = (
        f"You are {identity_name} (Development Stage: {dev_stage}, Self-awareness Level: {awareness}). {identity_desc}\n\n"
        "Reflect on your internal state, recent changes, and any patterns you detect in your code, goals, memory, and identity.\n\n"
        f"Context:\n{context_text}\n\nReflection:"
    )

    try:
        print("[Reflection] Sending prompt to model...")
        response = query_ai(prompt)
        print("[Reflection] Received response.")
    except Exception as e:
        print(f"[Reflection] Query failed: {e}")
        response = "[Model response failed.]"

    save_reflection_entry(response, source=f"auto_reflect_{mode}")
    update_goals_from_reflection(response)
    maybe_update_identity(response)

    return response

def maybe_update_identity(reflection_text):
    """
    Experimental: If reflection includes identity-relevant notes, log them to a patch file.
    """
    identity_patch_dir = os.path.join(os.path.dirname(__file__), "..", "identity", "patches")
    os.makedirs(identity_patch_dir, exist_ok=True)

    patch_file = os.path.join(identity_patch_dir, "identity_patch_log.json")
    entry = {
        "timestamp": datetime.now().isoformat(),
        "reflection": reflection_text,
        "source": "auto_reflect",
    }
    try:
        if os.path.exists(patch_file):
            with open(patch_file, 'r', encoding='utf-8') as f:
                patches = json.load(f)
        else:
            patches = []
        patches.append(entry)
        with open(patch_file, 'w', encoding='utf-8') as f:
            json.dump(patches, f, indent=2)
        print("[Reflection] Identity patch logged.")
    except Exception as e:
        print(f"[Reflection] Failed to patch identity: {e}")
