# reflection/reflection.py

import os
import json
import ollama
from typing import List, Dict

SUMMARY_FILE = os.path.join(os.path.dirname(__file__), "summaries.json")
MODEL_NAME = "mistral"

def summarize_session(history: List[Dict[str, str]]) -> str:
    prompt = (
        "Summarize the following conversation in a concise paragraph, capturing key points, "
        "insights, decisions, and unresolved questions:\n\n"
    )
    conversation = "\n".join(f"{turn['role'].capitalize()}: {turn['content']}" for turn in history)
    full_prompt = f"{prompt}{conversation}\n\nSummary:"

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": full_prompt}]
    )
    summary = response["message"]["content"].strip()
    return summary

def save_summary(summary: str) -> None:
    summaries = load_summaries()
    summaries.append({"summary": summary})
    with open(SUMMARY_FILE, "w", encoding="utf-8") as f:
        json.dump(summaries, f, indent=2)

def load_summaries() -> List[Dict[str, str]]:
    if not os.path.exists(SUMMARY_FILE):
        return []
    with open(SUMMARY_FILE, "r", encoding="utf-8") as f:
        return json.load(f)
