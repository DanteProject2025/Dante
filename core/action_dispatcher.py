from typing import Callable, Dict, Any


class ActionDispatcher:
    """
    Handles mapping intents (and slots) to callable actions.
    Use register_action to add/replace new intent-action mappings.
    """

    def __init__(self):
        self.actions: Dict[str, Callable[..., Any]] = {}

    def register_action(self, intent: str, func: Callable[..., Any]):
        self.actions[intent] = func

    def dispatch(self, intent: str, slots: dict) -> Any:
        if intent in self.actions:
            return self.actions[intent](**slots)
        return f"[No action registered for intent: {intent}]"
