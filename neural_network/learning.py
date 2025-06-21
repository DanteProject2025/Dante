def hebbian_learning(neural_graph, learning_rate=0.05, threshold=0.6):
    """
    Hebbian learning rule: Strengthen connections between nodes that are co-activated.
    """
    activations = neural_graph.activations
    for src, dst in neural_graph.graph.edges():
        src_act = activations.get(src, 0)
        dst_act = activations.get(dst, 0)
        if src_act > threshold and dst_act > threshold:
            old_weight = neural_graph.graph[src][dst].get('weight', 1.0)
            new_weight = old_weight + learning_rate
            neural_graph.graph[src][dst]['weight'] = new_weight
            print(f"[Hebbian] {src} -> {dst}: {old_weight:.3f} -> {new_weight:.3f}")

def reward_modulation(neural_graph, reward_signal=1.0, mod_factor=0.5):
    """
    Modulate activations and weights based on reward.
    """
    for node in neural_graph.activations:
        neural_graph.activations[node] *= 1 + reward_signal * mod_factor
        neural_graph.activations[node] = min(neural_graph.activations[node], 1.0)
    for u, v, data in neural_graph.graph.edges(data=True):
        if reward_signal > 0.5:
            data['weight'] = min(data.get('weight', 1.0) + reward_signal * mod_factor, 10.0)

def decay_edges(neural_graph, decay_rate=0.01, min_weight=0.05):
    """
    Decay edge weights and prune weak connections.
    """
    for src, dst, data in list(neural_graph.graph.edges(data=True)):
        old_weight = data.get('weight', 1.0)
        new_weight = old_weight * (1 - decay_rate)
        neural_graph.graph[src][dst]['weight'] = new_weight
        if new_weight < min_weight:
            print(f"[Plasticity] Pruned edge {src} -> {dst}")
            neural_graph.graph.remove_edge(src, dst)
