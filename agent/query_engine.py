# === agent/query_engine.py ===
import shutil
import subprocess


def query_ai(prompt: str) -> str:
    if not shutil.which("ollama"):
        raise RuntimeError("Ollama binary not found. Please install/configure Ollama before chatting.")

    print("[AI] Querying Mistral via Ollama...")
    print(f"[DEBUG] Prompt sent:\n{prompt[:200]}...")

    result = subprocess.run(
        ["ollama", "run", "mistral"],
        input=prompt.encode(),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    if result.returncode != 0:
        raise RuntimeError(f"Ollama failed: {result.stderr.decode()}")

    output = result.stdout.decode()
    print("[AI] Query complete.")
    return output.strip()
