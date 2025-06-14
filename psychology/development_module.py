from .module import Module


class DevelopmentModule(Module):
    def __init__(self, config):
        super().__init__(config)
        # track current stage, age, milestones
        self.stage = config.get("domain")

    def on_event(self, event: dict):
        # generic handler
        pass

    def stage_transition(self, payload: dict):
        new_stage = payload.get("new_stage")
        self.stage = new_stage
        # notify memory of capacity change
        self.trigger("memory.update_capacity", {"new_stage": new_stage})

    def development_task(self, payload: dict):
        # triggered after memory retrieval
        print(f"DevelopmentModule received retrieval event: {payload}")
