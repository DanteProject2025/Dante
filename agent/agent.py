# agent/agent.py

import os
import ollama
from typing import List, Dict

from memory.memory import query_similar, ingest_from_folder
from history.history import load_history, append_to_history
from reflection.reflection import summarize_session, save_summary

# ─── CONFIG ──────────────────────────────────────────────────
MODEL_NAME = "mistral"

SYSTEM_PROMPT = {
    "role": "system",
    "content": (
        "You are Dante, a helpful and curious AI assistant who learns from "
        "lab notebooks and experiments. You develop insights, notice trends, "
        "and ask clarifying questions when needed. Speak clearly and concisely."
    )
}

# How many retrieved docs to include
TOP_K = 3

# Where JSON experiment logs live (so we can re-ingest each run)
DOCS_FOLDER = os.path.join(os.path.dirname(__file__), "..", "memory", "docs")
# ─────────────────────────────────────────────────────────────

class Agent:
    def __init__(self):
        # 1. Ingest any docs in memory/docs into ChromaDB at startup
        ingest_from_folder(DOCS_FOLDER)
        # 2. Load past conversation history
        self.history = load_history()  # [{"role":..., "content":...}, ...]

    def build_context(self, user_query: str) -> str:
        """
        Retrieves top-K similar documents from memory and formats them.
        """
        results = query_similar(user_query, top_k=TOP_K)
        if not results:
            return ""
        lines = ["=== Retrieved Context ==="]
        for idx, doc in enumerate(results, start=1):
            meta = doc["metadata"]
            date = meta.get("date", "unknown")
            # materials was stored as string already
            materials = meta.get("materials", "")
            text = doc["document"]
            lines.append(f"[{idx}] ({date}; {materials}) {text}")
        lines.append("=========================\n")
        return "\n".join(lines)

    def make_message_list(self, user_query: str) -> List[Dict[str, str]]:
        """
        Builds the full messages list (system + history + retrieved context + new user query).
        """
        messages = [SYSTEM_PROMPT]

        # 1. Append past history (if any)
        messages.extend(self.history)  # each item is {"role":..., "content":...}

        # 2. Add retrieved context
        context_block = self.build_context(user_query)
        if context_block:
            # Treat context as a "system" message to the model
            messages.append({"role": "system", "content": context_block})

        # 3. Finally, add the new user query
        messages.append({"role": "user", "content": user_query})
        return messages
    
    def reflect_and_save_summary(self):
        summary = summarize_session(self.history)
        save_summary(summary)
        return summary

    def chat(self, user_query: str) -> str:
        """
        1. Builds messages (including system, history, context, user).  
        2. Calls Ollama.  
        3. Appends both user and assistant turns to history.  
        4. Returns assistant's reply.
        """
        messages = self.make_message_list(user_query)
        response = ollama.chat(model=MODEL_NAME, messages=messages)
        assistant_reply = response["message"]["content"]

        # Save to history
        append_to_history("user", user_query)
        append_to_history("assistant", assistant_reply)
        # Also update in-memory history so subsequent turns include them
        self.history.extend([
            {"role": "user", "content": user_query},
            {"role": "assistant", "content": assistant_reply}
        ])

        return assistant_reply
