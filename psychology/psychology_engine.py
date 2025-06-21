import json

from .domain_manager import DomainManager
from .event_bus import EventBus
from neural_network import NeuralGraph

class PsychologyEngine:
    def __init__(self, registry_path: str, rules_path: str):
        cfg = json.load(open(registry_path, "r"))["dante_psychology"]
        module_names = cfg.get("modules") or list(cfg.get("registry", {}).keys())
        self.domains = {name: DomainManager(name, "") for name in module_names}
        self.rules = json.load(open(rules_path, "r"))["interaction_matrix"]

        # --- Neural network initialization ---
        self.neural_graph = NeuralGraph()
        self.module_node_map = {}
        for name in module_names:
            node_id = self.neural_graph.add_module(name, module_type="psychology")
            self.module_node_map[name] = node_id

        # --- Neural connection wiring ---
        for rule in self.rules:
            src = rule["source_domain"]
            tgt = rule["target_domain"]
            if src in self.module_node_map and tgt in self.module_node_map:
                self.neural_graph.connect(self.module_node_map[src], self.module_node_map[tgt],
                                         event_type=rule.get("source_event", "event"),
                                         weight=1.0)

        self._wire_rules()

    def _wire_rules(self):
        for rule in self.rules:
            src_evt = f"{rule['source_domain']}.{rule['source_event']}"
            tgt_dom = rule["target_domain"]
            action = rule["target_action"]
            mapping = rule.get("mapping", {})
        for rule in self.rules:
            src = rule["source_domain"]
            tgt = rule["target_domain"]
            # Only wire if both exist (should always be true if registry is valid)
            if src in self.module_node_map and tgt in self.module_node_map:
                self.neural_graph.connect(self.module_node_map[src], self.module_node_map[tgt],
                                         event_type=rule.get("source_event", "event"),
                                         weight=1.0)
            def handler(payload, tgt=tgt_dom, act=action, mapv=mapping):
                mapped = {out: payload.get(inp) for inp, out in mapv.items()}
                # Support both direct and alias lookups:
                dom = self.domains.get(tgt) or self.domains.get(f"{tgt}_module")
                if not dom:
                    raise KeyError(f"Target domain '{tgt}' not found in domains: {list(self.domains.keys())}")
                for mod in dom.all_modules():
                    getattr(mod, act)(mapped)

            EventBus.subscribe(src_evt, handler)

    def run_event(self, domain: str, event_name: str, payload: dict):
        EventBus.publish(f"{domain}.{event_name}", payload)
        # Propagate neural activity for this event
        node_id = self.module_node_map.get(domain)
        if node_id is not None:
            self.neural_graph.set_activation(node_id, 1.0)
            self.neural_graph.propagate_activity([node_id], steps=1)
            # Optionally, plasticity learning on each event
            from neural_network.plasticity import hebbian_learning, decay_edges
            hebbian_learning(self.neural_graph.graph, self.neural_graph.activations)
            decay_edges(self.neural_graph.graph)
    def run_event(self, domain: str, event_name: str, payload: dict):
        EventBus.publish(f"{domain}.{event_name}", payload)
        node_id = self.module_node_map.get(domain)
        if node_id is not None:
            self.neural_graph.set_activation(node_id, 1.0)
            self.neural_graph.propagate_activity([node_id], steps=1)
    
            # Plasticity updates
            plasticity.hebbian_learning(self.neural_graph.graph, self.neural_graph.activations)
            plasticity.decay_edges(self.neural_graph.graph)

            # Reward-based modulation if present
            reward_signal = payload.get('reward', 0.0)
            if reward_signal > 0:
                reward.apply_reward_modulation(self.neural_graph.graph, self.neural_graph.activations, reward_signal)

            # Consolidation during offline or special events
            if event_name == "offline_consolidation":
                consolidation.consolidate_memory(self.neural_graph.graph, self.neural_graph.activations)

        