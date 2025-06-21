# core/chat_engine.py

import ollama  # or use openai if you're switching later


class ChatEngine:
    def __init__(self, model="mistral"):
        self.model = model

    def build_prompt(self, history):
        return [
            {
                "role": "system",
                "content": "You are Dante, a helpful, emotionally intelligent lab assistant. Keep replies clear, brief, and humanlike."},
            *
            history]

    def construct_message(self, chat_history):
        prompt = self.build_prompt(chat_history)
        return {"model": self.model, "messages": prompt}

    def query(self, message_construct):
        try:
            response = ollama.chat(**message_construct)
            return response["message"]["content"]
        except Exception as e:
            return f"[ERROR] Failed to query model: {e}"
