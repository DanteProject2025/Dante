from collections import defaultdict


class EventBus:
    _subscribers = defaultdict(list)

    @classmethod
    def subscribe(cls, event_name: str, handler):
        cls._subscribers[event_name].append(handler)

    @classmethod
    def publish(cls, event_name: str, payload: dict):
        for handler in cls._subscribers.get(event_name, []):
            handler(payload)
