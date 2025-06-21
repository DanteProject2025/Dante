import networkx as nx
import numpy as np
import uuid

class NeuralGraph:
    def __init__(self):
        self.graph = nx.DiGraph()
        self.activations = {}

    def add_module(self, name, module_type="generic", meta=None):
        node_id = f"{name}_{uuid.uuid4().hex[:6]}"
        self.graph.add_node(node_id, name=name, type=module_type, meta=meta or {}, state="idle")
        self.activations[node_id] = 0.0
        return node_id

    def connect(self, src_id, dst_id, event_type, weight=1.0, synapse_type="excitatory"):
        self.graph.add_edge(src_id, dst_id, event=event_type, weight=weight, synapse_type=synapse_type)

    def set_activation(self, node_id, value):
        self.activations[node_id] = np.clip(value, 0.0, 1.0)
        self.graph.nodes[node_id]['state'] = 'active' if value > 0.5 else 'idle'

    def propagate_activity(self, steps=1, threshold=0.4):
        # Basic forward propagation (non-recursive)
        for _ in range(steps):
            new_acts = self.activations.copy()
            for node in self.graph.nodes:
                activation = 0.0
                for pred in self.graph.predecessors(node):
                    w = self.graph[pred][node]['weight']
                    syn_type = self.graph[pred][node]['synapse_type']
                    val = self.activations[pred] * w
                    activation += val if syn_type == "excitatory" else -val
                # Sigmoid squashing
                new_acts[node] = 1/(1+np.exp(-activation))
            self.activations = new_acts
            active = [k for k, v in self.activations.items() if v > threshold]
            print(f"[Propagate] Active nodes: {active}")

    def get_graph(self):
        return self.graph

    def get_activations(self):
        return self.activations

    def save_json(self, path="neural_graph.json"):
        data = {
            "modules": [
                {
                    "id": n,
                    "name": d.get("name", n),
                    "type": d.get("type", "generic"),
                    "meta": d.get("meta", {}),
                    "state": d.get("state", "idle"),
                } for n, d in self.graph.nodes(data=True)
            ],
            "connections": [
                {
                    "src": u,
                    "dst": v,
                    "weight": d.get("weight", 1.0),
                    "event": d.get("event", ""),
                    "synapse_type": d.get("synapse_type", "excitatory"),
                } for u, v, d in self.graph.edges(data=True)
            ],
            "activations": self.activations
        }
        import json
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
        print(f"[NeuralGraph] Saved to {path}")

    @classmethod
    def load_json(cls, path="neural_graph.json"):
        import json
        with open(path, "r") as f:
            data = json.load(f)
        ng = cls()
        id_map = {}
        for node in data["modules"]:
            new_id = ng.add_module(
                name=node.get("name"),
                module_type=node.get("type", "generic"),
                meta=node.get("meta", {}),
            )
            id_map[node["id"]] = new_id
            ng.graph.nodes[new_id]["state"] = node.get("state", "idle")
        for edge in data["connections"]:
            ng.connect(
                id_map[edge["src"]],
                id_map[edge["dst"]],
                event_type=edge.get("event", ""),
                weight=edge.get("weight", 1.0),
                synapse_type=edge.get("synapse_type", "excitatory"),
            )
        # Restore activations
        acts = data.get("activations", {})
        for old_id, value in acts.items():
            if old_id in id_map:
                ng.set_activation(id_map[old_id], value)
        print(f"[NeuralGraph] Loaded from {path}")
        return ng
