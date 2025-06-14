# psychology/memory_strategies_module.py
from .module import Module


class MemoryStrategiesModule(Module):
    """
    Implements mnemonic strategies like acronyms, loci, peg-word, and keyword.
    """

    def __init__(self, config):
        super().__init__(config)
        self.strategies = config.get("modules", [])[0].get("submodules", [])

    def on_event(self, event: dict):
        strat = event.get("strategy")
        if strat in {s["name"] for s in self.strategies}:
            print(f"[Strategies] Using {strat}")

    def chunking(self, payload: dict):
        data = payload.get("data", "")
        # simplistic chunk: group by 3
        chunks = [data[i : i + 3] for i in range(0, len(data), 3)]
        print(f"[Strategies] Chunked into {chunks}")

    def rehearsal(self, payload: dict):
        mode = payload.get("type")
        print(f"[Strategies] Rehearsal mode: {mode}")

    def spacing(self, payload: dict):
        print("[Strategies] Spaced practice applied.")
