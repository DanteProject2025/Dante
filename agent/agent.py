import os
from typing import Dict, List

import ollama

from code_memory.embed_code import collection as code_collection
from history.history import append_to_history, load_history
from memory.memory import ingest_from_folder, query_similar
from reflection.reflection import reflect, save_summary, summarize_session

# ─── CONFIG ──────────────────────────────────────────────────
MODEL_NAME = "mistral"
TOP_K = 3  # docs returned from each store

SYSTEM_PROMPT = {
    "role": "system",
    "content": (
        "You are Dante, a helpful and curious AI assistant who learns from "
        "lab notebooks and source code. Speak clearly and concisely, ask "
        "clarifying questions when needed."
    ),
}

DOCS_FOLDER = os.path.join(os.path.dirname(__file__), "..", "memory", "docs")
# ─────────────────────────────────────────────────────────────


class Agent:
    def __init__(self):
        # Refresh lab-note memory store
        ingest_from_folder(DOCS_FOLDER)
        # Load chat history
        self.history = load_history()

    @staticmethod
    def _looks_like_code(text: str) -> bool:
        lowered = text.lower()
        code_terms = ("function", "class", ".py", "def ", "refactor", "(", ")", "_")
        return any(t in lowered for t in code_terms)

    def build_context(self, user_query: str) -> str:
        # Choose appropriate vector store
        if self._looks_like_code(user_query):
            res = code_collection.query(query_texts=[user_query], n_results=TOP_K)
            docs = res["documents"][0]
            metas = res["metadatas"][0]
        else:
            hits = query_similar(user_query, top_k=TOP_K)
            docs = [h["document"] for h in hits]
            metas = [h["metadata"] for h in hits]

        if not docs:
            return ""

        lines = ["=== Retrieved Context ==="]
        for i, doc in enumerate(docs, 1):
            tag = metas[i - 1].get("file") or metas[i - 1].get("date", "unknown")
            lines.append(f"[{i}] ({tag}) {doc}")
        lines.append("=========================")
        return "\n".join(lines)

    def make_message_list(self, user_query: str) -> List[Dict[str, str]]:
        msgs = [SYSTEM_PROMPT]
        msgs.extend(self.history)
        ctx = self.build_context(user_query)
        if ctx:
            msgs.append({"role": "system", "content": ctx})
        msgs.append({"role": "user", "content": user_query})
        return msgs

    def chat(self, user_query: str) -> str:
        # Build and send messages
        messages = self.make_message_list(user_query)
        response = ollama.chat(model=MODEL_NAME, messages=messages)
        reply = response["message"]["content"]

        # Update history stores
        append_to_history("user", user_query)
        append_to_history("assistant", reply)
        self.history.extend(
            [
                {"role": "user", "content": user_query},
                {"role": "assistant", "content": reply},
            ]
        )

        # Light reflection to update identity, memory, and learning
        try:
            reflect(mode="light")
        except Exception as e:
            print(f"[Agent] Light reflection failed: {e}")

        return reply

    def reflect_and_save_summary(self) -> str:
        # Summarize the entire session
        convo_history = load_history()
        summary = summarize_session(convo_history)
        save_summary(summary)

        # Deep reflection for integration, emotional memory, and learning
        try:
            deep_ref = reflect(mode="deep")
            # Optionally, log deep reflection into history
            append_to_history("system", f"[Deep Reflection]\n{deep_ref}")
            self.history.append(
                {"role": "system", "content": f"[Deep Reflection]\n{deep_ref}"}
            )
        except Exception as e:
            print(f"[Agent] Deep reflection failed: {e}")

        return summary
