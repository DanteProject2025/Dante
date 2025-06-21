# quick_save_demo.py

from neural_network.graph import NeuralGraph
from neural_network.persistence import save_graph, save_activations

ng = NeuralGraph()

# Add demo nodes and edges
id1 = ng.add_module("Input", "input")
id2 = ng.add_module("Hidden", "hidden")
id3 = ng.add_module("Output", "output")
ng.connect(id1, id2, "signal", weight=0.9)
ng.connect(id2, id3, "signal", weight=0.8)

# Demo activations (optional, for testing)
ng.activations[id1] = 0.7
ng.activations[id2] = 0.3
ng.activations[id3] = 0.1

# Save!
save_graph(ng, "neural_graph.gml")
save_activations(ng, "activations.json")
print("Demo neural network saved.")