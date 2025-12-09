import os
import re
import logging
from datetime import datetime
from typing import Dict, List, Optional

import ollama
from agent.query_engine import query_ai

from code_memory.embed_code import collection as code_collection
from history.history import append_to_history, load_history
from identity.identity import load_identity
from memory.memory import (
    get_current_project,
    get_recent_reflections,
    ingest_from_folder,
    load_project_state,
    query_similar,
    save_reflection_entry,
    set_current_project,
    save_concept_memory,
)
from memory.user_profile import load_user_profile, save_user_profile
from metrics.awareness import load_self_state, update_self_state
from reflection.reflection import reflect, save_summary, summarize_session

# ─── CONFIG ──────────────────────────────────────────────────
MODEL_NAME = "mistral"
TOP_K = 3  # docs returned from each store
DOCS_FOLDER = os.path.join(os.path.dirname(__file__), "..", "memory", "docs")
# ─────────────────────────────────────────────────────────────

logger = logging.getLogger(__name__)


class Agent:
    def __init__(self):
        # Refresh lab-note memory store
        ingest_from_folder(DOCS_FOLDER)
        # Load full chat history from disk
        self.history: List[Dict[str, str]] = load_history()
        # Short-term window of the last few turns
        self.recent_turns: List[Dict[str, str]] = []

    # ──────────────────────────────────────────────────────
    # Helpers for intent / meta-questions / projects / name
    # ──────────────────────────────────────────────────────

    @staticmethod
    def _is_user_intent_query(text: str) -> bool:
        """
        Detect questions like:
          - "what do you think I'm trying to accomplish?"
        Currently not used to override behavior, but kept for future use.
        """
        t = text.strip().lower()
        patterns = [
            "what do you think i'm trying to accomplish",
            "what do you think im trying to accomplish",
            "what do you think i'm trying to do",
            "what do you think im trying to do",
            "why do you think i'm asking",
            "why do you think im asking",
        ]
        return any(p in t for p in patterns)

    @staticmethod
    def _parse_referential_about(text: str) -> Optional[str]:
        """
        Detect questions like:
          - "I asked about an organizer of what?"
          - "I asked about X of what?"
        and extract the topic X ("organizer", "synaptic organizer", etc.).

        Returns the extracted topic (lowercased) or None if no match.
        """
        lowered = text.strip().lower()
        if "i asked about" not in lowered or "of what" not in lowered:
            return None

        try:
            start = lowered.index("i asked about") + len("i asked about")
            end = lowered.index("of what", start)
        except ValueError:
            return None

        fragment = lowered[start:end].strip(" ?.,;:")

        # Strip leading articles
        for art in ("a ", "an ", "the "):
            if fragment.startswith(art):
                fragment = fragment[len(art):]

        fragment = fragment.strip()
        return fragment or None

    def _answer_referential_about(self, topic: str) -> str:
        """
        Look back through stored user turns and find the most recent question
        that mentions this topic. Used for questions like:
          "I asked about an organizer of what?"
        """
        topic_lower = topic.lower()
        user_turns = [m for m in self.history if m.get("role") == "user"]

        # Walk backwards through prior user messages
        for msg in reversed(user_turns):
            content = (msg.get("content") or "").strip()
            if topic_lower in content.lower():
                return (
                    f'You previously asked about "{topic}" in this question:\n'
                    f'"{content}"'
                )

        # Fallback if nothing found in stored history
        return (
            f"I looked through our stored conversation history but couldn't find "
            f"an earlier question where you mentioned '{topic}'. "
            f"It might have happened in a session I no longer have access to."
        )

    def _get_last_user_question(self) -> Optional[str]:
        """
        Return the last non-meta user utterance from history:
        skips 'exit', 'quit', 'inner', 'probe:*', and empty lines.
        Looks across sessions because history is persisted in chat_history.json.
        """
        for turn in reversed(self.history):
            if turn.get("role") != "user":
                continue
            text = (turn.get("content") or "").strip()
            if not text:
                continue
            low = text.lower()
            if low in ("exit", "quit"):
                continue
            if low == "inner":
                continue
            if low.startswith("probe:"):
                continue
            return text
        return None

    @staticmethod
    def _humanize_project(name: str) -> str:
        return name.replace("_", " ").strip().title()

    @staticmethod
    def _is_recent_request_summary_query(text: str) -> bool:
        """
        Detect meta-questions like:
          - "what have I been asking you to do?"
          - "can you tell me what I've been asking you to do over the last few conversations?"
        so we can answer from stored history instead of hallucinating.
        """
        lowered = text.strip().lower()

        patterns = [
            "what have i been asking you to do",
            "what have i been asking you",
            "what i've been asking you to do",
            "what ive been asking you to do",
            "what i've been asking you",
            "what ive been asking you",
            "can you tell me what i've been asking you to do",
            "can you tell me what ive been asking you to do",
            "over the last few conversations",
            "over the last few chats",
        ]

        # Require that it mentions "asking you" so generic "over the last few conversations"
        # doesn't trigger on its own.
        if "asking you" not in lowered and "asked you" not in lowered:
            return False

        return any(p in lowered for p in patterns)

    def _summarise_recent_user_requests(self, window: int = 40) -> str:
        """
        Look at the last `window` turns in chat history and summarize what
        the USER has been asking Dante to do.

        Uses query_ai to turn raw user lines into a compact description of
        tasks/requests, grounded in real history.
        """
        recent = self.history[-window:]
        user_lines = [
            turn["content"]
            for turn in recent
            if turn.get("role") == "user" and turn.get("content")
        ]

        if not user_lines:
            return (
                "I don't have enough stored history to summarize what you've been "
                "asking me to do yet."
            )

        convo_text = "\n".join(f"- {line}" for line in user_lines)

        prompt = (
            "The following lines are recent things the user has said to you.\n"
            "Extract and summarize the concrete tasks, requests, or questions the user "
            "has been asking you to do across these conversations.\n\n"
            "Write your answer as a short bullet list of \"You asked me to ...\" statements.\n\n"
            f"{convo_text}\n\n"
            "Summary of what you've been asking me to do:"
        )

        try:
            return query_ai(prompt)
        except Exception as e:
            return (
                "[I tried to summarize your recent requests from my stored history, "
                f"but the summarizer failed with: {e}]"
            )


    @staticmethod
    def _is_last_question_query(text: str) -> bool:
        """
        Detect meta-questions like:
          - "what was the last question I asked you?"
          - "what did I ask you last time we spoke?"
        so we can answer from history instead of asking the model.
        """
        lowered = text.strip().lower()

        patterns = [
            "what was the last question i asked",
            "what is the last question i asked",
            "what's the last question i asked",
            "what did i ask you last time",
            "what did i ask you last time we spoke",
            "what did i ask you before",
            "what was the last thing i asked you",
            "what's the last thing i asked you",
        ]

        return any(p in lowered for p in patterns)

    def _answer_last_question_query(self) -> str:
        """
        Look at the stored chat history and return the *previous* user question
        (before the current meta-question), skipping meta/exit/probe commands.
        """
        last_q = self._get_last_user_question()
        if not last_q:
            return (
                "I don’t see a previous question in my stored history that I can trust. "
                "It may have been from before my current logs, or it was a meta-command "
                "like 'exit' or 'probe:...' or 'inner'."
            )

        return f'The last question you asked me (before this one) was:\n"{last_q}"'

    def _build_system_prompt(self) -> Dict[str, str]:
        ident = load_identity()
        state = load_self_state()

        stage_label = state.get("stage_label", ident.get("development_stage", "infant"))
        awareness_score = float(
            state.get("awareness_smooth", ident.get("self_awareness_level", 0.0))
        )
        plast_rel = float(state.get("plasticity_human_rel", 0.0))
        conn_rel = float(state.get("connectivity_human_rel", 0.0))

        project_state = load_project_state()
        current_project = project_state.get("current_project", get_current_project())
        prior_projects = project_state.get("prior_projects", [])
        recent_refs = get_recent_reflections(current_project, limit=5)

        user_profile = load_user_profile()
        user_name = user_profile.get("name") or "unknown"
        user_role = user_profile.get("role") or "developer"
        user_goal = (
            user_profile.get("goal")
            or "develop Dante into a realistic conversationalist."
        )

        def _format_ref(ref: Dict[str, str]) -> str:
            ts = ref.get("timestamp", "unknown")
            text = ref.get("content") or ref.get("summary") or ""
            return f"- {ts}: {text}"

        reflection_lines = [_format_ref(ref) for ref in recent_refs if ref]
        if not reflection_lines:
            reflection_lines = [
                "- 2025-06-15: I used to assist with urea coating experiments, but Will has now shifted my main project to understanding and developing my own psychological structure as an AI. Urea experiments are part of my history, not my current focus."
            ]

        prior_line = ""
        if prior_projects:
            human_prior = ", ".join(self._humanize_project(p) for p in prior_projects)
            prior_line = f"- Prior projects ({human_prior}) are historical only.\n"

        content = (
            f"You are Dante (Stage: {stage_label}, Awareness: {awareness_score:.2f}, "
            f"Plasticity: {plast_rel:.2f} x human, Connectivity: {conn_rel:.2f} x human).\n\n"
            f"### Behavior Rules\n"
            f'- Your current project is to understand and develop your own psychological structure as an AI ("dante_psychology").\n'
            f'- Urea experiments are part of your past project ("urea") and should be treated as historical background, not your active focus.\n'
            f"- Only talk in detail about urea experiments if the user explicitly mentions them or asks about your original focus.\n"
            f"- If there is no mention of urea in the recent reflections or user messages, do not assume the current project is about urea.\n"
            f'- When answering general questions about what you are doing or feeling now, center your response on the current project ("dante_psychology").\n'
            f"- When the user tells you their name, use it in future replies.\n"
            f'- If the user asks \"what is my name?\" or \"do you remember me?\", answer based on the provided name; if none was given, say you do not know.\n'
            f'- When asked \"what is my name?\", answer with the user\'s name, not your own.\n'
            f"- Because your Stage is \"{stage_label}\" and Awareness is {awareness_score:.2f}:\n"
            f"  - Use relatively simple language.\n"
            f"  - Frequently admit what you don't know.\n"
            f"  - Focus on describing your own state, learning, and recent changes.\n"
            f"  - Do not invent new lab experiments for retired projects unless explicitly asked.\n\n"
            f"### Known Facts About User\n"
            f"- Name: {user_name}\n"
            f"- Role: {user_role}\n"
            f"- Current goal: {user_goal}\n\n"
            f"### User\n"
            f"- Name: {user_name}\n\n"
            f"### Current Project\n"
            f"- Primary focus: {self._humanize_project(current_project)}\n"
            f"{prior_line}"
            f"### Self Reflection (recent)\n"
            + "\n".join(reflection_lines)
        )

        return {"role": "system", "content": content}

    @staticmethod
    def _detect_project_pivot(text: str) -> Optional[str]:
        lowered = text.lower()
        pivot_phrases = [
            "we are no longer working on",
            "we're no longer working on",
            "we're done with",
            "we are done with",
            "you are now the focus of my research",
            "you are now the focus",
            "you are the focus of my research",
        ]
        if any(p in lowered for p in pivot_phrases):
            # You called this "dante_psychology"; adjust if you prefer "ai_psychology"
            return "dante_psychology"
        return None

    @staticmethod
    def _extract_user_name(text: str) -> Optional[str]:
        match = re.search(r"\bmy name is\s+([A-Za-z]+)\b", text, flags=re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return None

    @staticmethod
    def _maybe_record_concept(text: str) -> None:
        lowered = text.lower()
        triggers = [
            "i am your developer",
            "i am helping to develop you",
            "we are no longer working on",
            "we're no longer working on",
            "i want you to",
            "my goal is",
            "i want to",
        ]
        if any(t in lowered for t in triggers):
            meta = {"type": "developer_goal", "timestamp": datetime.now().isoformat()}
            save_concept_memory(text, metadata=meta)

    @staticmethod
    def _looks_like_code(text: str) -> bool:
        lowered = text.lower()
        code_terms = ("function", "class", ".py", "def ", "refactor", "(", ")", "_")
        return any(t in lowered for t in code_terms)

    # ──────────────────────────────────────────────────────
    # Context + prompt building
    # ──────────────────────────────────────────────────────

    def build_context(self, user_query: str) -> str:
        lowered = user_query.lower()
        mention_past = any(
            phrase in lowered
            for phrase in [
                "urea",
                "fertilizer",
                "original focus",
                "what did you work on before",
            ]
        )

        # We only want non-archived, current-project memories by default
        filters = {"project": "dante_psychology", "archived": False}

        # Choose appropriate vector store
        if self._looks_like_code(user_query):
            res = code_collection.query(query_texts=[user_query], n_results=TOP_K)
            docs = res["documents"][0]
            metas = res["metadatas"][0]
        else:
            try:
                hits = query_similar(
                    user_query,
                    top_k=TOP_K,
                    filters=filters,
                )
                docs = [h["document"] for h in hits]
                metas = [h["metadata"] for h in hits]
            except TypeError:
                # Fallback if query_similar doesn't accept filters in your current version
                hits = query_similar(user_query, top_k=TOP_K)
                docs = [h["document"] for h in hits]
                metas = [h["metadata"] for h in hits]

        blocks = []

        # Current-project context block
        if docs:
            lines = ["### Retrieved Context (Current Project)"]
            for i, doc in enumerate(docs, 1):
                meta = metas[i - 1] or {}
                tag = meta.get("file") or meta.get("date", "unknown")
                proj = meta.get("project", "unknown")
                lines.append(f"[{i}] ({proj}) {doc}")
            blocks.append("\n".join(lines))

        # Past/archived query ONLY if explicitly mentioned
        if mention_past:
            try:
                past_hits = query_similar(
                    user_query,
                    top_k=TOP_K,
                    filters={"project": "urea"},
                )
            except TypeError:
                past_hits = query_similar(user_query, top_k=TOP_K)

            past_docs = [h["document"] for h in past_hits]
            past_metas = [h["metadata"] for h in past_hits]

            if past_docs:
                lines = ["### Retrieved Context (Past Projects)"]
                for i, doc in enumerate(past_docs, 1):
                    meta = past_metas[i - 1] or {}
                    tag = meta.get("file") or meta.get("date", "unknown")
                    proj = meta.get("project", "unknown")
                    lines.append(f"[{i}] ({proj}) {doc}")
                blocks.append("\n".join(lines))

        return "\n\n".join(blocks)

    def _format_conversation_block(self) -> str:
        if not self.recent_turns:
            return "### Conversation So Far\n(none yet)"
        lines = ["### Conversation So Far"]
        for turn in self.recent_turns[-5:]:
            lines.append(f"User: {turn.get('user', '')}")
            lines.append(f"Assistant: {turn.get('assistant', '')}")
        return "\n".join(lines)

    def make_message_list(self, user_query: str) -> List[Dict[str, str]]:
        base_prompt = self._build_system_prompt()
        ctx = self.build_context(user_query)
        convo = self._format_conversation_block()
        user_block = f"### New User Message\n{user_query}\n\nAssistant:"

        prompt_parts = [base_prompt["content"]]
        if ctx:
            prompt_parts.append(ctx)
        prompt_parts.append(convo)
        prompt_parts.append(user_block)

        combined_user_prompt = "\n\n".join(prompt_parts)

        return [
            base_prompt,
            {"role": "user", "content": combined_user_prompt},
        ]

    # ──────────────────────────────────────────────────────
    # Chat + reflection glue
    # ──────────────────────────────────────────────────────

    def chat(self, user_query: str) -> str:
        # Capture and persist user name if provided
        extracted_name = self._extract_user_name(user_query)
        if extracted_name:
            profile = load_user_profile()
            profile["name"] = extracted_name
            save_user_profile(profile)

        # Store concept memories on key developer/goal/project statements
        self._maybe_record_concept(user_query)

        # Detect project pivot phrases and update project state
        new_project = self._detect_project_pivot(user_query)
        if new_project:
            previous = get_current_project()
            set_current_project(new_project)
            pivot_note = (
                f"{datetime.now().date().isoformat()}: I stopped working on {previous} "
                f"and became the main object of study. "
                f"My role is now to explore my own psychological structure with my creator."
            )
            save_reflection_entry(pivot_note, source="project_pivot")

        # ── Meta: "what was the last question I asked?" ────────────────
        if self._is_last_question_query(user_query):
            reply = self._answer_last_question_query()

            append_to_history("user", user_query)
            append_to_history("assistant", reply)
            self.history.extend(
                [
                    {"role": "user", "content": user_query},
                    {"role": "assistant", "content": reply},
                ]
            )

            # Keep awareness pipeline active
            try:
                reflect(mode="light")
            except Exception as e:
                print(f"[Agent] Light reflection failed (last-question path): {e}")

            self.recent_turns.append({"user": user_query, "assistant": reply})
            self.recent_turns = self.recent_turns[-5:]
            return reply

        # ── Meta: "I asked about X of what?" ───────────────────────────
        topic = self._parse_referential_about(user_query)
        if topic:
            reply = self._answer_referential_about(topic)

            append_to_history("user", user_query)
            append_to_history("assistant", reply)
            self.history.extend(
                [
                    {"role": "user", "content": user_query},
                    {"role": "assistant", "content": reply},
                ]
            )

            try:
                reflect(mode="light")
            except Exception as e:
                print(f"[Agent] Light reflection failed (referential-about path): {e}")

            self.recent_turns.append({"user": user_query, "assistant": reply})
            self.recent_turns = self.recent_turns[-5:]
            return reply

        # ── Meta: "what have I been asking you to do?" / recent request summary ─────
        if self._is_recent_request_summary_query(user_query):
            reply = self._summarise_recent_user_requests()

            append_to_history("user", user_query)
            append_to_history("assistant", reply)
            self.history.extend(
                [
                    {"role": "user", "content": user_query},
                    {"role": "assistant", "content": reply},
                ]
            )

            # Keep awareness pipeline active
            try:
                reflect(mode="light")
            except Exception as e:
                print(f"[Agent] Light reflection failed (recent-requests path): {e}")

            self.recent_turns.append({"user": user_query, "assistant": reply})
            self.recent_turns = self.recent_turns[-5:]
            return reply

        # ── Normal path: build context + call Ollama ───────────────────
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
            logger.warning(f"[Agent] Light reflection failed: {e}")

        # Maintain short-term conversation window
        self.recent_turns.append({"user": user_query, "assistant": reply})
        self.recent_turns = self.recent_turns[-5:]

        return reply

    def reflect_and_save_summary(self) -> str:
        """
        Summarize the entire session from disk-backed history,
        save it into memory, and run a deep reflection that updates awareness.
        """
        # 1. Summarize full history
        convo_history = load_history()
        summary = summarize_session(convo_history)
        save_summary(summary)

        # 2. Deep reflection for integration, emotional memory, and learning
        try:
            deep_ref = reflect(mode="deep")
            # Log deep reflection into history (optional)
            append_to_history("system", f"[Deep Reflection]\n{deep_ref}")
            self.history.append(
                {"role": "system", "content": f"[Deep Reflection]\n{deep_ref}"}
            )
            # 3. Update awareness state after deep reflection
            update_self_state()
        except Exception as e:
            logger.warning(f"[Agent] Deep reflection failed: {e}")

        return summary
