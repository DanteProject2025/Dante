import matplotlib.pyplot as plt
import networkx as nx

def plot_graph(neural_graph, with_weights=True, with_state=False):
    G = neural_graph if isinstance(neural_graph, nx.DiGraph) else neural_graph.graph
    pos = nx.spring_layout(G, seed=42, k=0.7, iterations=200)

    # Smaller node size and font
    node_labels = {}
    for node, data in G.nodes(data=True):
        lbl = data.get('name', node)
        if with_state:
            lbl += f"\n[{data.get('state', '')}]"
        node_labels[node] = lbl

    # Color nodes by type
    node_types = [data.get('type', 'other') for _, data in G.nodes(data=True)]
    color_map = {'input': '#86b3f7', 'output': '#f7d486', 'hidden': '#9af786', 'other': '#dddddd'}
    node_colors = [color_map.get(t, '#cccccc') for t in node_types]

    plt.figure(figsize=(13, 9))
    nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=500, alpha=0.95)
    nx.draw_networkx_labels(G, pos, labels=node_labels, font_size=9, font_weight='bold')
    
    edge_weights = [G[u][v]['weight'] for u, v in G.edges()]
    nx.draw_networkx_edges(
        G, pos,
        width=[max(1, w * 2.5) for w in edge_weights],
        edge_color=edge_weights,
        edge_cmap=plt.cm.Blues,
        arrowsize=17,
        alpha=0.70,
        connectionstyle='arc3,rad=0.13'
    )
    if with_weights:
        # Use only the weight (rounded) as edge label, or event+weight if you like
        edge_labels = {(u, v): f"{G[u][v]['weight']:.2f}" for u, v in G.edges()}
        nx.draw_networkx_edge_labels(
            G, pos, edge_labels=edge_labels, font_color="gray", font_size=7,
            label_pos=0.45, rotate=False, bbox=dict(alpha=0.0, edgecolor='none')
        )
    plt.title("Dante Neural Graph (Readable Visualization)")
    plt.axis('off')
    plt.tight_layout()
    plt.show()