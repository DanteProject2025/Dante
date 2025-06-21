class ActionDispatcher:
    def dispatch(self, intent: str, slots: dict) -> str:
        return f"Action executed for intent: {intent}"
