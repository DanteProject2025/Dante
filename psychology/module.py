from .event_bus import EventBus


class Module:
    def __init__(self, config: dict):
        self.config = config
        self.name = config.get("domain") or config.get("module")

    def on_event(self, event: dict):
        """Override in subclass to handle incoming events."""
        pass

    def trigger(self, event_name: str, payload: dict):
        """Publish a new event onto the bus."""
        EventBus.publish(event_name, payload)
