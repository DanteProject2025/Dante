# psychology/working_memory_module.py
from .module import Module


class WorkingMemoryModule(Module):
    """
    Manages the phonological loop, visuospatial sketchpad, central executive, and episodic buffer.
    """

    def __init__(self, config):
        super().__init__(config)
        self.components = config.get("modules", [])[0].get("submodules", [])
        self.capacity = config.get("modules", [])[1].get("description", "")
        self.serial = {
            m["name"]: m for m in config.get("modules", [])[2].get("submodules", [])
        }
        self.storage = []

    def on_event(self, event: dict):
        action = event.get("action")
        payload = event.get("payload", {})
        if hasattr(self, action):
            getattr(self, action)(payload)

    def maintain(self, payload: dict):
        item = payload.get("item")
        if len(self.storage) < 7:
            self.storage.append(item)
            print(f"[WM] Maintained: {item}")
        else:
            print("[WM] Capacity exceeded")

    def recall_serial(self, payload: dict):
        print(f"[WM] Serial recall order: {self.storage}")

    def primacy_effect(self, payload: dict):
        if self.storage:
            print(f"[WM] Primacy: {self.storage[0]}")

    def recency_effect(self, payload: dict):
        if self.storage:
            print(f"[WM] Recency: {self.storage[-1]}")
