import json
import time
from typing import Dict, Any, List, Callable, Union, Tuple
from .intent_classifier import IntentClassifier
from .action_dispatcher import ActionDispatcher
from .context_manager import ContextManager

class DialogueManager:
    """
    Advanced DialogueManager that... (Documentation unchanged)
    """
    def __init__(self,
                 intent_config_path: str = 'modules/intent.json',
                 max_history: int = 50,
                 confirm_threshold: float = 0.5):
        # ... (initialization code unchanged)

    def register_pre_processor(self, fn: Callable[[str], str]):
        """Register pre-processing middleware."""
        self.pre_processors.append(fn)

    def register_post_processor(self, fn: Callable[[str], str]):
        """Register post-processing middleware."""
        self.post_processors.append(fn)

    def process_message(self, message: str) -> Union[str, Tuple[str, str]]:
        # ... (process_message code unchanged)

    def _handle_confirmation(self, message: str) -> str:
        # ... (_handle_confirmation code unchanged)

    def _init_intent_state(self, intent: str):
        # ... (_init_intent_state code unchanged)

    def _collect_slots(self, slots: Dict[str, Any]):
        # ... (_collect_slots code unchanged)

    def _reset_intent_state(self):
        # ... (_reset_intent_state code unchanged)

    def get_history(self) -> List[Dict[str, Any]]:
        # ... (get_history code unchanged)