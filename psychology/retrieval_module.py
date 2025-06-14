# psychology/retrieval_module.py
from .module import Module


class RetrievalModule(Module):
    """
    Handles recall, recognition, relearning, cues, interference, and mood effects.
    """

    def __init__(self, config):
        super().__init__(config)
        self.methods = {m["name"]: m for m in config.get("modules", [])}

    def on_event(self, event: dict):
        action = event.get("action")
        payload = event.get("payload", {})
        if hasattr(self, action):
            getattr(self, action)(payload)

    def recall_free(self, payload: dict):
        print("[Retrieval] Performing free recall.")

    def recall_cued(self, payload: dict):
        print("[Retrieval] Performing cued recall.")

    def recognition(self, payload: dict):
        print("[Retrieval] Performing recognition.")

    def relearning(self, payload: dict):
        print("[Retrieval] Performing relearning.")

    def context_dependent(self, payload: dict):
        print("[Retrieval] Context-dependent retrieval.")

    def state_dependent(self, payload: dict):
        print("[Retrieval] State-dependent retrieval.")

    def interference_proactive(self, payload: dict):
        print("[Retrieval] Proactive interference effects.")

    def interference_retroactive(self, payload: dict):
        print("[Retrieval] Retroactive interference effects.")

    def encoding_specificity(self, payload: dict):
        print("[Retrieval] Encoding specificity match.")

    def mood_congruence(self, payload: dict):
        print("[Retrieval] Mood-congruent retrieval.")
