import json
import time
from typing import Dict, Any, List, Callable, Union, Tuple, Optional
from .intent_classifier import IntentClassifier
from .action_dispatcher import ActionDispatcher
from .context_manager import ContextManager

class DialogueManager:
    """
    Advanced DialogueManager: handles context, intent, slot-filling, and turn-by-turn dialogue for an AI agent.
    """

    def __init__(
        self,
        intent_config_path: str = 'modules/intent.json',
        max_history: int = 50,
        confirm_threshold: float = 0.5
    ):
        self.intent_config_path = intent_config_path
        self.max_history = max_history
        self.confirm_threshold = confirm_threshold
        self.context_manager = ContextManager()
        self.intent_classifier = IntentClassifier()
        self.action_dispatcher = ActionDispatcher()
        self.history: List[Dict[str, Any]] = []
        self.pre_processors: List[Callable[[str], str]] = []
        self.post_processors: List[Callable[[str], str]] = []
        self.current_intent: Optional[str] = None
        self.slot_state: Dict[str, Any] = {}
        self.confirming: bool = False

    def register_pre_processor(self, fn: Callable[[str], str]):
        self.pre_processors.append(fn)

    def register_post_processor(self, fn: Callable[[str], str]):
        self.post_processors.append(fn)

    def process_message(self, message: str) -> Union[str, Tuple[str, str]]:
        """Run a message through the dialogue pipeline and return AI response (or response, intent)."""
        # Preprocess
        for fn in self.pre_processors:
            message = fn(message)
        
        # Intent classification
        intent = self.intent_classifier.classify(message)
        self.current_intent = intent
        
        # Slot filling (stub)
        slots = self._extract_slots(message, intent)
        self._collect_slots(slots)
        
        # Action dispatch
        response = self.action_dispatcher.dispatch(intent, slots)
        self.context_manager.update(message)
        
        # Postprocess
        for fn in self.post_processors:
            response = fn(response)
        
        # Save history
        turn = {
            "timestamp": time.time(),
            "input": message,
            "intent": intent,
            "slots": slots,
            "response": response
        }
        self.history.append(turn)
        if len(self.history) > self.max_history:
            self.history.pop(0)
        return response

    def update_context(self):
        """Update any context as needed (stub, expand as required)."""
        # e.g. add coreference resolution, context pruning, etc.
        pass

    def _extract_slots(self, message: str, intent: str) -> Dict[str, Any]:
        # Stub: slot extraction logic goes here
        # Example: if intent is "book_flight" and message has "to Paris", extract destination=Paris
        return {}

    def _collect_slots(self, slots: Dict[str, Any]):
        self.slot_state.update(slots)

    def _reset_intent_state(self):
        self.current_intent = None
        self.slot_state.clear()
        self.confirming = False

    def get_context(self):
        return self.context_manager.get_context()

    def get_history(self) -> List[Dict[str, Any]]:
        return self.history.copy()
