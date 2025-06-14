# psychology/identity_module.py
from .module import Module


class IdentityModule(Module):
    def __init__(self, config):
        super().__init__(config)

    def update(self, payload):
        print("Identity updated")
