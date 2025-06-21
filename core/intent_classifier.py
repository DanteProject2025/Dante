import re
import json
from typing import Dict, Any, Optional


class IntentClassifier:
    """
    Rule-based + keyword + pattern matching intent classifier.
    Can be extended to use ML/NLP models for real intent classification.
    Loads config from a JSON or use defaults.
    """

    def __init__(self, config_path: Optional[str] = None):
        self.intent_patterns = {}
        if config_path:
            try:
                with open(config_path, "r") as f:
                    self.intent_patterns = json.load(f)
            except Exception:
                self.intent_patterns = self._default_patterns()
        else:
            self.intent_patterns = self._default_patterns()

    def _default_patterns(self):
        # Fallback intents: customize with your actual domains!
        return {
            "greet": [r"\bhello\b", r"\bhi\b", r"\bhey\b"],
            "goodbye": [r"\bbye\b", r"\bsee you\b"],
            "get_time": [r"\btime\b", r"\bclock\b"],
            "ask_identity": [r"\bwho (are|r) you\b", r"\byour name\b"],
            "affirm": [r"\byes\b", r"\bok\b", r"\bcorrect\b"],
            "deny": [r"\bno\b", r"\bnot\b", r"\bwrong\b"],
            "default": [r".*"]
        }

    def classify(self, message: str) -> str:
        msg = message.lower().strip()
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, msg):
                    return intent
        return "default"
