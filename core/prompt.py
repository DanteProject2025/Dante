import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))


class PromptBuilder:
    def __init__(self, context_manager=None):
        self.context_manager = context_manager

    def build(self, user_input: str) -> str:
        if self.context_manager:
            pieces = []
            for item in self.context_manager:
                if isinstance(item, dict):
                    role = item.get("role", "ctx")
                    msg = item.get("message", str(item))
                    pieces.append(f"{role}: {msg}")
                else:
                    pieces.append(str(item))
            context_str = " | ".join(pieces)
        else:
            context_str = ""
        return f"{context_str} >> {user_input}" if context_str else f"{user_input}"
