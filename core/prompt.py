import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))


class PromptBuilder:
    def __init__(self, context_manager=None):
        self.context_manager = context_manager

    def build(self, user_input: str) -> str:
        context_str = " | ".join(self.context_manager) if self.context_manager else ""
        return f"{context_str} >> {user_input}" if context_str else f"{user_input}"
