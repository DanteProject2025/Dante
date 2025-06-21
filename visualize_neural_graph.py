import matplotlib.pyplot as plt
import networkx as nx
from neural_network.graph import NeuralGraph

def build_nx_graph_from_neuralgraph(ng: NeuralGraph) -> nx.DiGraph:
    G = nx.DiGraph()
    for node, attrs in ng.graph.nodes(data=True):
        G.add_node(node, **attrs)

    for u, v, data in ng.graph.edges(data=True):
        G.add_edge(u, v, **data)

    return G

def visualize_neural_graph(neural_graph: NeuralGraph):
    nx_graph = build_nx_graph_from_neuralgraph(neural_graph)

    plt.figure(figsize=(14, 10))
    pos = nx.spring_layout(nx_graph, seed=42)

    edge_weights = [nx_graph[u][v].get('weight', 1.0) for u, v in nx_graph.edges()]
    nx.draw_networkx_nodes(nx_graph, pos, node_color='skyblue', node_size=800)
    nx.draw_networkx_labels(nx_graph, pos, font_size=12, font_weight='bold')

    nx.draw_networkx_edges(
        nx_graph, pos,
        width=[w * 3 for w in edge_weights],
        edge_color=edge_weights,
        edge_cmap=plt.cm.Blues,
        arrowsize=20,
        connectionstyle='arc3,rad=0.1'
    )

    plt.title("NeuralGraph Visualization: Nodes and Weighted Connections")
    plt.axis('off')
    plt.show()

if __name__ == "__main__":
    ng = NeuralGraph()

    # Example: Load your real neural network JSON file if exists
    try:
        ng.load_from_json("neural_network_data.json")
    except FileNotFoundError:
        print("[visualize_neural_graph] neural_network_data.json not found. Starting with empty graph.")

    visualize_neural_graph(ng)


