from .module import Module


class LearningModule(Module):
    def __init__(self, config):
        super().__init__(config)
        # internal store for learned associations
        self.associations = {}

    def on_event(self, event: dict):
        # default handler (optional)
        pass

    def acquisition_complete(self, payload: dict):
        # payload might contain 'stimulus' and 'strength'
        stim = payload.get("stimulus")
        strength = payload.get("strength", 1.0)
        # store or update association
        self.associations[stim] = self.associations.get(stim, 0) + strength
        # trigger memory encoding
        self.trigger("memory.encode_trace", {"stimulus": stim, "strength": strength})

    def reinforce(self, payload: dict):
        # memory retrieval success can reinforce learning
        item = payload.get("item")
        reward = payload.get("accuracy", 0.5)
        if item in self.associations:
            self.associations[item] += reward

    def signal_error(self, payload: dict):
        # memory retrieval failure produces a prediction error
        item = payload.get("item")
        error = payload.get("error", 0)
        # adjust association accordingly
        self.associations[item] = max(0, self.associations.get(item, 0) - error)
