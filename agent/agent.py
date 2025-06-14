import os
from typing import List, Dict

import ollama

from memory.memory import query_similar, ingest_from_folder
from history.history import load_history, append_to_history
from reflection.reflection import summarize_session, save_summary
from code_memory.embed_code import collection as code_collection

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
    # ── INIT ────────────────────────────────────────────────
    def __init__(self):
        ingest_from_folder(DOCS_FOLDER)         # refresh lab-note memory
        self.history = load_history()           # past chat turns

    # ── CODE/EXPERIMENT ROUTING ────────────────────────────
    @staticmethod
    def _looks_like_code(text: str) -> bool:
        lowered = text.lower()
        code_terms = (
            "function",
            "class",
            ".py",
            "def ",
            "refactor",
            "(",
            ")",
            "_",          # ingest_from_folder, etc.
        )
        return any(t in lowered for t in code_terms)

    def build_context(self, user_query: str) -> str:
        """Return a formatted context block from the correct vector store."""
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
        lines.append("=========================\n")
        return "\n".join(lines)

    # ── MESSAGE BUILDING ───────────────────────────────────
    def make_message_list(self, user_query: str) -> List[Dict[str, str]]:
        msgs: List[Dict[str, str]] = [SYSTEM_PROMPT]
        msgs.extend(self.history)                                # past turns
        ctx = self.build_context(user_query)
        if ctx:
            msgs.append({"role": "system", "content": ctx})      # context block
        msgs.append({"role": "user", "content": user_query})
        return msgs

    # ── CHAT ───────────────────────────────────────────────
    def chat(self, user_query: str) -> str:
        messages = self.make_message_list(user_query)
        response = ollama.chat(model=MODEL_NAME, messages=messages)
        reply = response["message"]["content"]

        append_to_history("user", user_query)
        append_to_history("assistant", reply)
        self.history.extend(
            [{"role": "user", "content": user_query},
             {"role": "assistant", "content": reply}]
        )
        return reply

    # ── SESSION REFLECTION ─────────────────────────────────
    def reflect_and_save_summary(self) -> str:
        convo_history = load_history()
        summary = summarize_session(convo_history)
        save_summary(summary)
        return summary
