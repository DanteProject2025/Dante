# psychology/memory_types_module.py
from .module import Module


class MemoryTypesModule(Module):
    """
    Tracks sensory, short-term, and long-term memory types.
    """

    def __init__(self, config):
        super().__init__(config)
        self.types = {m["name"]: m for m in config.get("modules", [])}

    def on_event(self, event: dict):
        mem = event.get("memory_type")
        if mem in self.types:
            print(f"[Types] Accessing {mem} memory: {self.types[mem]['description']}")
