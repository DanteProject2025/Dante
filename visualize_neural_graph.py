import matplotlib.pyplot as plt
import networkx as nx
from neural_network.graph import NeuralGraph
class NeuralGraph:
    def __init__(self):
        import networkx as nx
        self.graph = nx.DiGraph()  # or whatever graph you use

    # Add this method so len() works
    def __len__(self):
        return len(self.graph)

    # Also add __iter__ if needed, so NetworkX functions work with it
    def __iter__(self):
        return iter(self.graph)

    # You might also want to proxy attribute access to self.graph for convenience
    def __getattr__(self, attr):
        return getattr(self.graph, attr)
    
def visualize_neural_graph(neural_graph):
    plt.figure(figsize=(14, 10))
    pos = nx.spring_layout(neural_graph.graph, seed=42)  # Use internal graph here

    edge_weights = [neural_graph.graph[u][v].get('weight', 1.0) for u, v in neural_graph.graph.edges()]

    nx.draw_networkx_nodes(neural_graph.graph, pos, node_color='skyblue', node_size=800)
    nx.draw_networkx_labels(neural_graph.graph, pos, font_size=12, font_weight='bold')
    nx.draw_networkx_edges(
        neural_graph.graph, pos,
        width=[w * 3 for w in edge_weights],  # Scale edge widths by weight
        edge_color=edge_weights,
        edge_cmap=plt.cm.Blues,
        arrowsize=20,
        connectionstyle='arc3,rad=0.1'
    )

    plt.title("NeuralGraph Visualization: Nodes and Weighted Connections")
    plt.axis('off')
    plt.show()
# Usage example: Replace 'ng' with your actual NeuralGraph instance
if __name__ == "__main__":
    from neural_network.graph import NeuralGraph
    ng = NeuralGraph()
    
    # Add some example nodes and weighted edges
    ng.graph.add_node("Input")
    ng.graph.add_node("Hidden")
    ng.graph.add_node("Output")
    
    ng.graph.add_edge("Input", "Hidden", weight=0.6)
    ng.graph.add_edge("Hidden", "Output", weight=0.9)
    ng.graph.add_edge("Input", "Output", weight=0.2)
    
    visualize_neural_graph(ng)
    
if __name__ == "__main__":
    from neural_network.graph import NeuralGraph
    ng = NeuralGraph()
    # (You might want to load or build your neural graph here before visualizing)
    visualize_neural_graph(ng)

