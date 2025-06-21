import networkx as nx

# Assuming your plasticity functions are in plasticity.py
from neural_network.plasticity import decay_edges, strengthen_connection, hebbian_learning

# Create a simple directed graph with weighted edges
G = nx.DiGraph()
G.add_edge("A", "B", weight=0.5)
G.add_edge("B", "C", weight=0.7)
G.add_edge("C", "A", weight=0.2)

# Simulated activations
activations = {
    "A": 0.8,
    "B": 0.9,
    "C": 0.4,
}

print("Before decay:")
for src, dst, data in G.edges(data=True):
    print(f"{src}->{dst} weight={data['weight']}")

decay_edges(G, decay_rate=0.1, min_weight=0.15)

print("\nAfter decay:")
for src, dst, data in G.edges(data=True):
    print(f"{src}->{dst} weight={data['weight']}")

strengthen_connection(G, "B", "C", amount=0.3, cap=1.5)

print("\nAfter strengthening B->C:")
for src, dst, data in G.edges(data=True):
    print(f"{src}->{dst} weight={data['weight']}")

hebbian_learning(G, activations, learning_rate=0.2)

print("\nAfter Hebbian learning:")
for src, dst, data in G.edges(data=True):
    print(f"{src}->{dst} weight={data['weight']}")
