class ContextManager:
    def __init__(self):
        self.memory = []

    def update(self, message: str):
        self.memory.append(message)

    def get_context(self):
        return self.memory