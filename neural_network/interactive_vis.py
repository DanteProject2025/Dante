# neural_network/interactive_vis.py

from pyvis.network import Network
import networkx as nx

def pyvis_neural_graph(neural_graph, activations=None, export_html="neural_graph.html"):
    G = neural_graph.graph if hasattr(neural_graph, "graph") else neural_graph
    net = Network(height="700px", width="1000px", notebook=False, directed=True)
    for node, data in G.nodes(data=True):
        color = "cornflowerblue" if data.get("type") == "input" else \
                "goldenrod" if data.get("type") == "output" else "lightgreen"
        label = data.get("name", node)
        if activations and node in activations:
            label += f" ({activations[node]:.2f})"
        net.add_node(node, label=label, color=color)
    for u, v, data in G.edges(data=True):
        net.add_edge(u, v, value=data.get("weight", 1.0), title=f"{data.get('event','')}: {data.get('weight', 1.0):.2f}")
    net.show(export_html)
    print(f"[Export] Saved interactive HTML: {export_html}")
