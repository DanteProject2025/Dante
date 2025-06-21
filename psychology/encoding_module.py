# psychology/encoding_module.py
from .module import Module


class EncodingModule(Module):
    """
    Handles encoding operations based on config (levels of processing, elaboration, etc.).
    """

    def __init__(self, config):
        super().__init__(config)
        # config['modules'] contains definitions from encoding.json
        self.settings = {m["name"]: m for m in config.get("modules", [])}

    def on_event(self, event: dict):
        # Dispatch events dynamically to submodule methods
        action = event.get("action")
        payload = event.get("payload", {})
        if hasattr(self, action):
            getattr(self, action)(payload)

    def levels_of_processing(self, payload: dict):
        print(
            f"[Encoding] Depth: {
                payload.get('depth')} using settings: {
                self.settings.get('levels_of_processing')}")

    def elaboration(self, payload: dict):
        print("[Encoding] Performing elaboration.")

    def organization(self, payload: dict):
        print("[Encoding] Organizing information.")

    def dual_coding(self, payload: dict):
        print("[Encoding] Applying dual coding.")

    def self_reference(self, payload: dict):
        print("[Encoding] Self-reference enhancement.")
