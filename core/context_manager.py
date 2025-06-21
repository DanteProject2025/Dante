from typing import List, Dict, Any, Optional


class ContextManager:
    """
    Tracks message history, recent turns, and can support context windowing,
    slot-filling, or structured memory for advanced conversation.
    """

    def __init__(self, max_len: int = 50):
        self.memory: List[Dict[str, Any]] = []
        self.max_len = max_len

    def update(self, message: str, role: str = "user"):
        entry = {"role": role, "message": message}
        self.memory.append(entry)
        if len(self.memory) > self.max_len:
            self.memory.pop(0)

    def get_context(self, window: Optional[int] = None) -> List[Dict[str, Any]]:
        if window:
            return self.memory[-window:]
        return self.memory

    def summarize(self) -> str:
        # Could use LLM summarization or basic heuristic
        return " | ".join(f"{m['role']}: {m['message']}" for m in self.memory[-5:])

    def clear(self):
        self.memory.clear()
