import json

from .domain_manager import DomainManager
from .event_bus import EventBus


class PsychologyEngine:
    def __init__(self, registry_path: str, rules_path: str):
        cfg = json.load(open(registry_path, "r"))["dante_psychology"]
        reg = cfg["registry"]
        self.domains = {name: DomainManager(name, reg[name]) for name in reg}
        self.rules = json.load(open(rules_path, "r"))["interaction_matrix"]
        self._wire_rules()

    def _wire_rules(self):
        for rule in self.rules:
            src_evt = f"{rule['source_domain']}.{rule['source_event']}"
            tgt_dom = rule["target_domain"]
            action = rule["target_action"]
            mapping = rule.get("mapping", {})

            def handler(payload, tgt=tgt_dom, act=action, mapv=mapping):
                mapped = {out: payload.get(inp) for inp, out in mapv.items()}
                for mod in self.domains[tgt].all_modules():
                    getattr(mod, act)(mapped)

            EventBus.subscribe(src_evt, handler)

    def run_event(self, domain: str, event_name: str, payload: dict):
        EventBus.publish(f"{domain}.{event_name}", payload)
