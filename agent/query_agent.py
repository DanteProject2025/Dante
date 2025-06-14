# === agent/query_engine.py ===

import json
import subprocess


def query_ai(prompt):
    print("[AI] Querying Mistral via Ollama...")
    result = subprocess.run(
        ["ollama", "run", "mistral"],
        input=json.dumps({"prompt": prompt}),
        text=True,
        capture_output=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Ollama call failed: {result.stderr}")
    return result.stdout.strip()
