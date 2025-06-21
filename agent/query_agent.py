import json
import subprocess
from .query_ai import query_ai


def run_ollama(prompt):
    """Runs a prompt through Ollama and returns the result"""
    print("[AI] Querying Mistral via Ollama...")

    # Run command with given prompt
    command = ["ollama", "--prompt", prompt]
    try:
        output = subprocess.check_output(
            command, universal_newlines=True
        )  # Capture output as string
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Ollama call failed with error: {e}")

    if output is None or output == "":
        raise RuntimeError("Empty output from Ollama")

    # If successful, return the result stripped of whitespace
    return output.strip()
