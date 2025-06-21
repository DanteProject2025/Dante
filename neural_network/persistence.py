import networkx as nx
import json

def save_graph(neural_graph, path="neural_graph.gml"):
    nx.write_gml(neural_graph.graph, path)
    print(f"[Persistence] Neural graph saved to {path}")

def load_graph(path="neural_graph.gml"):
    G = nx.read_gml(path)
    print(f"[Persistence] Neural graph loaded from {path}")
    return G

def save_activations(neural_graph, path="activations.json"):
    with open(path, "w") as f:
        json.dump(neural_graph.activations, f)
    print(f"[Persistence] Activations saved to {path}")

def load_activations(path="activations.json"):
    with open(path, "r") as f:
        acts = json.load(f)
    print(f"[Persistence] Activations loaded from {path}")
    return acts

# --- Optional test/demo block ---
if __name__ == "__main__":
    from neural_network.graph import NeuralGraph
    from neural_network.visualize import plot_graph

    ng = NeuralGraph()
    ng.graph = load_graph("neural_graph.gml")
    ng.activations = load_activations("activations.json")

    plot_graph(ng)
