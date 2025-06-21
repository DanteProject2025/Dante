import json

from .domain_manager import DomainManager
from .event_bus import EventBus


class PsychologyEngine:
    def __init__(self, registry_path: str, rules_path: str):
        # Load registry
        cfg = json.load(open(registry_path, "r"))["dante_psychology"]
        # Use "modules" if present, otherwise "registry" (to match test files)
        module_names = cfg.get("modules") or list(cfg.get("registry", {}).keys())
        self.domains = {name: DomainManager(name, "") for name in module_names}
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
                # Support both direct and alias lookups:
                dom = self.domains.get(tgt) or self.domains.get(f"{tgt}_module")
                if not dom:
                    raise KeyError(
                        f"Target domain '{tgt}' not found in domains: {
                            list(
                                self.domains.keys())}")
                for mod in dom.all_modules():
                    getattr(mod, act)(mapped)

            EventBus.subscribe(src_evt, handler)

    def run_event(self, domain: str, event_name: str, payload: dict):
        EventBus.publish(f"{domain}.{event_name}", payload)
