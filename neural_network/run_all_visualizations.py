import json
from neural_network.graph import NeuralGraph
from neural_network.visualize_advanced import layered_visualize
from neural_network.interactive_vis import pyvis_neural_graph

def build_ng_from_json(json_path):
    with open(json_path) as f:
        data = json.load(f)
    ng = NeuralGraph()
    id_map = {}
    for mod in data["modules"]:
        nid = ng.add_module(mod["name"], module_type=mod["type"], meta=mod)
        id_map[mod["id"]] = nid
    for conn in data["connections"]:
        ng.connect(
            id_map[conn["src"]],
            id_map[conn["dst"]],
            event_type=conn.get("event", "signal"),
            weight=conn.get("weight", 1.0),
            synapse_type=conn.get("synapse_type", "excitatory"),
        )
    return ng

if __name__ == "__main__":
    ng = build_ng_from_json("neural_network/neural_network_data.json")

    # (Optional) Simulate some activations for demo purposes
    for node in ng.graph.nodes:
        ng.activations[node] = 0.5

    layered_visualize(ng, activations=ng.activations, export_path="latest_neural_graph.png")
    pyvis_neural_graph(ng, ng.activations, export_html="latest_neural_graph.html")
