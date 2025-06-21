import matplotlib.pyplot as plt
import networkx as nx

def layered_visualize(neural_graph, activations=None, export_path=None):
    G = neural_graph.graph if hasattr(neural_graph, "graph") else neural_graph
    pos = nx.spring_layout(G, seed=42)
    edge_weights = [G[u][v].get("weight", 1.0) for u, v in G.edges()]
    node_colors = []
    for node, data in G.nodes(data=True):
        if data.get("type") == "input":
            node_colors.append("cornflowerblue")
        elif data.get("type") == "output":
            node_colors.append("goldenrod")
        else:
            node_colors.append("lightgreen")

    nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=900)
    nx.draw_networkx_labels(
        G, pos,
        labels={n: data.get("name", n) for n, data in G.nodes(data=True)},
        font_size=13, font_weight="bold"
    )
    nx.draw_networkx_edges(
        G, pos, 
        width=[2.5*w for w in edge_weights], edge_color=edge_weights,
        edge_cmap=plt.cm.Blues, arrows=True, arrowsize=25
    )
    nx.draw_networkx_edge_labels(
        G, pos, 
        edge_labels={(u, v): f"{G[u][v].get('event','')}\n{G[u][v].get('weight', 1.0):.2f}" for u,v in G.edges()},
        font_color="gray"
    )
    if activations:
        # Optional: Draw activations as node annotations
        for node, (x, y) in pos.items():
            act = activations.get(node, None)
            if act is not None:
                plt.text(x, y+0.07, f"{act:.2f}", ha="center", fontsize=10, color="red")

    plt.title("Dante Neural Graph (Readable Visualization)")
    plt.axis("off")
    if export_path:
        plt.savefig(export_path, bbox_inches="tight")
        print(f"[Export] Saved PNG: {export_path}")
    plt.show()